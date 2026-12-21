from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"/"processed"
ORDERS=DATA/"cleaned_orders.csv.gz"
LEDGER=DATA/"store_night_costs.csv"

st.set_page_config(page_title="Zippto Night Owl",page_icon="🌙",layout="wide")
st.title("Zippto Night Owl")
st.caption("Are late-night orders making or losing money? | Delivered orders | IST")

@st.cache_data
def load():
    d=pd.read_csv(ORDERS)
    d["created_at_ist"]=pd.to_datetime(d.created_at_ist,utc=True).dt.tz_convert("Asia/Kolkata")
    d["local_date"]=pd.to_datetime(d.local_date).dt.date
    l=pd.read_csv(LEDGER)
    l["night_date"]=pd.to_datetime(l.night_date).dt.date
    return d,l

if not ORDERS.exists() or not LEDGER.exists():
    st.error("Processed data is missing. Put the original CSVs in data/raw/ and run `python src/prepare_data.py`.")
    st.stop()

data,ledger=load()
data=data.loc[data.created_at_ist>=pd.Timestamp("2026-09-28",tz="Asia/Kolkata")].copy()
cities=sorted(data.city_clean.dropna().unique())
bands=["00–03 Night","04–07 Early morning","08–11 Morning","12–15 Afternoon","16–19 Evening","20–23 Late evening"]
weeks=sorted(data.week_start.unique())
groups=["control","free_delivery"]

with st.sidebar:
    st.header("Explore")
    c=st.multiselect("City",cities,default=cities)
    b=st.multiselect("Hour band",bands,default=bands)
    w=st.multiselect("Week starting",weeks,default=weeks)
    g=st.multiselect("Experiment group",groups,default=groups)

scope=data[data.city_clean.isin(c)&data.week_start.isin(w)]
view=scope[scope.hour_band.isin(b)&scope.experiment_group.isin(g)].copy()

if w and c:
    week_dates=[]
    for ws in w:
        start=pd.Timestamp(ws).date()
        week_dates.extend([(start+pd.Timedelta(days=i)) for i in range(7)])
    led=ledger[ledger.city.isin(c)&ledger.night_date.isin(week_dates)]
    stranded=float(led.unallocated_cost.sum())
else:
    stranded=0.0
all_night=scope[scope.hour<4]
selected_night=all_night[all_night.experiment_group.isin(g)]
share=len(selected_night)/len(all_night) if len(all_night) else 0
unallocated_selected=stranded*share if "00–03 Night" in b else 0.0

n=view.order_id.nunique()
gmv=view.gmv.sum()
aov=view.gmv.mean() if n else 0
repeat_counts=view[view.hour<4].groupby("customer_id").order_id.nunique()
repeat=(repeat_counts.ge(2).mean()*100) if len(repeat_counts) else 0
on_time=(view.delivered_minutes<=view.promised_minutes).mean()*100 if n else 0
cm_total=view.variable_margin.sum()-view.night_store_cost_allocated.sum()-unallocated_selected
cm_order=cm_total/n if n else 0

k=st.columns(6)
for col,label,value in zip(k,["Orders","GMV","AOV","CM / order","Night repeat","On-time"],
    [f"{n:,}",f"₹{gmv:,.0f}",f"₹{aov:,.0f}",f"₹{cm_order:,.2f}",f"{repeat:.1f}%",f"{on_time:.1f}%"]):
    col.metric(label,value)

left,right=st.columns(2)
with left:
    st.subheader("Weekly orders")
    trend=view.groupby("week_start").order_id.nunique().reset_index(name="orders")
    if len(trend):
        st.plotly_chart(px.line(trend,x="week_start",y="orders",markers=True),use_container_width=True)
with right:
    st.subheader("Contribution by hour band")
    h=view.groupby("hour_band",observed=False).agg(
        variable_margin=("variable_margin","sum"),store_cost=("night_store_cost_allocated","sum"),
        orders=("order_id","nunique")).reset_index()
    h["contribution"]=h.variable_margin-h.store_cost
    if len(h):
        st.plotly_chart(px.bar(h,x="hour_band",y="contribution",hover_data=["orders"]),use_container_width=True)

st.subheader("City × hour-band economics")
detail=view.groupby(["city_clean","hour_band"],observed=False).agg(
    orders=("order_id","nunique"),gmv=("gmv","sum"),net_revenue=("net_revenue","sum"),
    rider_cost=("rider_cost","sum"),packaging_cost=("packaging_cost","sum"),
    variable_margin=("variable_margin","sum"),night_store_cost=("night_store_cost_allocated","sum")
).reset_index()
detail["contribution"]=detail.variable_margin-detail.night_store_cost
detail["cm_per_order"]=detail.contribution/detail.orders.replace(0,pd.NA)
st.dataframe(detail,use_container_width=True,hide_index=True)

with st.expander("Order-level drill-down"):
    show=view.copy()
    show["on_time"]=show.delivered_minutes<=show.promised_minutes
    fields=["order_id","customer_id","city_clean","created_at_ist","hour_band","experiment_group",
            "gmv","refund_gmv","discount","delivery_fee","rider_cost","packaging_cost",
            "night_store_cost_allocated","contribution_margin","on_time"]
    st.dataframe(show[fields].sort_values("created_at_ist",ascending=False),use_container_width=True,hide_index=True)

st.divider()
st.subheader("Ask the data")
st.caption("Rule-based helper for common dashboard questions; it does not send data to an external AI service.")
q=st.chat_input("Ask about night margin, repeat rate, AOV, order count or on-time delivery")
if q:
    q=q.lower()
    if "worst" in q and ("city" in q or "margin" in q):
        t=data[data.hour<4].groupby("city_clean").agg(v=("variable_margin","sum"),c=("night_store_cost_allocated","sum"),n=("order_id","nunique")).reset_index()
        t["cm_order"]=(t.v-t.c)/t.n
        r=t.sort_values("cm_order").iloc[0]
        st.write(f"{r.city_clean} has the lowest night contribution: ₹{r.cm_order:,.2f} per night order.")
    elif "repeat" in q:
        st.write(f"Night repeat rate in the selected view: {repeat:.2f}%.")
    elif "aov" in q or "average order" in q:
        st.write(f"Average GMV per order in the selected view: ₹{aov:,.2f}.")
    elif "on-time" in q or "ontime" in q:
        st.write(f"On-time delivery in the selected view: {on_time:.2f}%.")
    elif "order" in q:
        st.write(f"The selected view contains {n:,} delivered orders.")
    else:
        st.write("Try: Which city has the worst night margin? What is the repeat rate? What is AOV? How many orders? What is on-time?")
