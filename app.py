from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"outputs"
st.set_page_config(page_title="Zippto Night Owl",page_icon="🌙",layout="wide")
st.title("Zippto Night Owl")
st.caption("Late-night grocery delivery economics | Analysis dashboard")

def read(name):
    p=OUT/name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

answers=read("answer_table.csv")
city=read("city_night_margin.csv")
weekly=read("weekly_night_demand.csv")
exp=read("experiment_summary.csv")
lift=read("weekly_experiment_lift.csv")
quality=read("data_quality_reconciliation.csv")

if answers.empty:
    st.error("Analysis outputs are missing. See README for setup instructions.")
    st.stop()

st.subheader("Executive snapshot")
def answer(no):
    row=answers.loc[answers.question_no.eq(no),"answer"]
    return str(row.iloc[0]) if len(row) else "—"
cols=st.columns(4)
for col,label,value in zip(cols,["Clean delivered orders","Night order share","Night CM / order","Night repeat rate"],
                           [answer(1),answer(3),answer(6).split(";")[0],answer(8).split("(")[0]]):
    col.metric(label,value)

left,right=st.columns(2)
with left:
    st.subheader("Night contribution by city")
    if not city.empty:
        st.plotly_chart(px.bar(city.sort_values("cm_per_order"),x="city_clean",y="cm_per_order",
            labels={"city_clean":"City","cm_per_order":"Contribution per night order (₹)"},
            hover_data=["orders","total_contribution"]),use_container_width=True)
with right:
    st.subheader("Weekly night demand")
    if not weekly.empty:
        st.plotly_chart(px.line(weekly,x="week_start",y="night_orders",markers=True,
            labels={"week_start":"Week starting","night_orders":"Delivered night orders"}),use_container_width=True)

st.subheader("Experiment: free delivery vs control")
if not exp.empty:
    st.dataframe(exp,use_container_width=True,hide_index=True)
if not lift.empty:
    st.plotly_chart(px.line(lift,x="week_start",y="lift_pct",markers=True,
        labels={"week_start":"Week starting","lift_pct":"Frequency lift (%)"}),use_container_width=True)

st.subheader("Answers to the 12 business questions")
st.dataframe(answers[["question_no","business_question","answer"]],use_container_width=True,hide_index=True)

with st.expander("Data quality reconciliation"):
    st.dataframe(quality,use_container_width=True,hide_index=True)

st.info("Decision: do not scale blanket free delivery overnight. Night orders show repeat demand, but current fully loaded contribution is negative. Test minimum basket, service fee or targeted incentives before expansion.")
st.caption("Definitions, assumptions, limitations and reproducibility steps are documented in README.md and reports/CFO_Memo.md.")
