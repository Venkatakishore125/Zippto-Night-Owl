from pathlib import Path
import json
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"

st.set_page_config(page_title="Zippto | Night Owl Analytics", page_icon="🌙", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root{--bg:#0b1120;--panel:#15223a;--line:#304361;--text:#edf3ff;--muted:#c2cee2;--teal:#55d6be}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(circle at 82% 0%,#1b2850 0%,transparent 28%),var(--bg);color:var(--text)}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1500px;padding-top:1.5rem;padding-bottom:2.5rem}
section[data-testid="stSidebar"]{background:#101a2d;border-right:1px solid var(--line)}
section[data-testid="stSidebar"] *{color:#e8efff}
/* Keep the city selector in the dashboard palette. */
section[data-testid="stSidebar"] [data-baseweb="tag"]{background:#1d5b61!important;border:1px solid #55d6be!important}
section[data-testid="stSidebar"] [data-baseweb="tag"] span{color:#f2fffc!important}
.hero{padding:28px 32px;border:1px solid #34496f;border-radius:22px;background:linear-gradient(115deg,#19294b,#28234e 58%,#16404a);margin-bottom:24px}
.kicker{color:#8be8d6;font-size:11px;font-weight:800;letter-spacing:2px}
.hero h1{color:#fff;font-size:34px;font-weight:800;margin:8px 0 4px}
.hero p{color:#c3cee3;margin:0;font-size:14px}
.heading{color:#f1f5ff;font-size:19px;font-weight:800;margin:22px 0 12px}
.kpi,.stat{background:linear-gradient(145deg,#1b2b49,#142139);border:1px solid #3a5074;border-radius:16px;padding:17px;min-height:125px}
.kpi-label,.stat-label{color:#d4def0;font-size:12px;font-weight:700}
.kpi-value,.stat-value{color:#fff;font-size:26px;font-weight:800;margin-top:8px}
.kpi-note,.stat-note{color:#b4c3dc;font-size:10px;margin-top:6px}
.insight{background:linear-gradient(110deg,#123a3a,#142b3c);border:1px solid #287d75;border-radius:16px;padding:18px;margin:16px 0;color:#e5f6f2}
.warning{background:#392a25;border:1px solid #80533f;border-radius:14px;padding:15px;color:#fff0e8}
div[data-testid="stDataFrame"]{border:1px solid #293b59;border-radius:12px;overflow:hidden}
.stTabs [data-baseweb="tab"]{color:#d1dced;font-weight:700}
.stTabs [aria-selected="true"]{color:#70e1ca!important}
.js-plotly-plot .plotly text{fill:#e1eafa!important}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def read_csv(name):
    p = OUT / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

@st.cache_data
def read_json(name):
    p = OUT / name
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}

answers = read_csv("answer_table.csv")
city = read_csv("city_night_margin.csv")
weekly = read_csv("weekly_night_demand.csv")
experiment = read_csv("experiment_summary.csv")
lift = read_csv("weekly_experiment_lift.csv")
quality = read_csv("data_quality_reconciliation.csv")
stats = read_json("experiment_statistics.json")

if answers.empty:
    st.error("Analysis outputs are missing. Check the outputs folder.")
    st.stop()

def answer(no):
    if not {"question_no","answer"}.issubset(answers.columns):
        return "—"
    rows = answers.loc[pd.to_numeric(answers.question_no,errors="coerce")==no,"answer"]
    return str(rows.iloc[0]) if not rows.empty else "—"

def money(v):
    try:
        n=float(v)
        return ("−" if n<0 else "") + "₹" + f"{abs(n):,.2f}"
    except (TypeError,ValueError):
        return str(v)

def styled(frame):
    return frame.style.set_properties(**{"background-color":"#142039","color":"#e7eefc","border-color":"#30415f"}).set_table_styles([
        {"selector":"th","props":[("background-color","#1d2d49"),("color","#eaf1ff"),("border-color","#30415f"),("font-weight","700")]},
        {"selector":"td","props":[("border-color","#30415f")]}
    ])

st.sidebar.markdown("## 🌙 Night Owl")
st.sidebar.caption("Explore late-night delivery performance")
if not city.empty and "city_clean" in city.columns:
    options=sorted(city.city_clean.dropna().unique().tolist())
    selected=st.sidebar.multiselect("📍 Choose cities",options,default=options,help="Select one or more cities to update the city comparison.")
    city_view=city[city.city_clean.isin(selected)].copy()
else:
    city_view=city.copy()
st.sidebar.divider()
st.sidebar.caption("Analysis window: 16 weeks")
st.sidebar.caption("Night definition: 00:00–03:59 IST")

st.markdown("""<div class="hero"><div class="kicker">ZIPTTO · BUSINESS INTELLIGENCE</div>
<h1>🌙 Night Owl Analytics</h1><p>Are late-night grocery orders creating sustainable value?</p>
<p style="margin-top:8px;color:#aebfda;font-size:12px">Demand · Customer behaviour · Unit economics · Experiment results</p></div>""",unsafe_allow_html=True)

def money_from_answer(no):
    import re
    raw=answer(no).replace(",","")
    m=re.search(r"₹\s*(-?\d+(?:\.\d+)?)",raw)
    return money(float(m.group(1))) if m else raw

st.markdown('<div class="heading">📌 Executive snapshot</div>',unsafe_allow_html=True)
kpis=[
    ("📦","Delivered orders",answer(1),"All 16 weeks · cleaned unique orders"),
    ("🌙","Night order share",answer(3),"Since launch · 00:00–03:59 IST"),
    ("💸","Night CM / order",money_from_answer(6),"Night vs day comparison · since launch"),
    ("🔁","Night repeat rate",answer(8).split("(")[0].strip(),"Returning night customers")
]
cols=st.columns(4)
for c,(ico,label,value,note) in zip(cols,kpis):
    with c:
        st.markdown(f'<div class="kpi"><div style="font-size:21px">{ico}</div><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)
st.caption("The delivered-order count covers all 16 weeks; launch metrics use the post-launch period.")

layout=dict(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans",color="#e5edff",size=13),margin=dict(l=18,r=18,t=48,b=25),
            xaxis=dict(tickfont=dict(color="#d5e0f2"),title_font=dict(color="#d5e0f2"),gridcolor="rgba(150,170,205,.16)"),
            yaxis=dict(tickfont=dict(color="#d5e0f2"),title_font=dict(color="#d5e0f2"),gridcolor="rgba(150,170,205,.16)"))

overview, exp_tab, answers_tab, quality_tab = st.tabs(["📊 Overview","🧪 Experiment","💡 Business answers","🛠️ Data quality"])

with overview:
    left,right=st.columns(2)
    with left:
        st.markdown('<div class="heading">🏙️ Night profitability by city</div>',unsafe_allow_html=True)
        if not city_view.empty and {"city_clean","cm_per_order"}.issubset(city_view.columns):
            plot=city_view.sort_values("cm_per_order").copy()
            plot["status"]=plot.cm_per_order.apply(lambda x:"Loss-making" if x<0 else "Positive")
            fig=px.bar(plot,x="city_clean",y="cm_per_order",color="status",
                       color_discrete_map={"Loss-making":"#f16f79","Positive":"#55d6be"},
                       labels={"city_clean":"City","cm_per_order":"Contribution / order (₹)","status":"Status"},
                       hover_data=[c for c in ["orders","total_contribution"] if c in plot.columns])
            fig.add_hline(y=0,line_dash="dot",line_color="#c7d2e5")
            fig.update_layout(**layout,showlegend=True,legend=dict(font=dict(color="#e5edff"),orientation="h",y=1.12))
            st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown('<div class="heading">📈 Weekly night demand</div>',unsafe_allow_html=True)
        if not weekly.empty and {"week_start","night_orders"}.issubset(weekly.columns):
            fig=px.line(weekly,x="week_start",y="night_orders",markers=True,
                        labels={"week_start":"Week starting","night_orders":"Delivered night orders"})
            fig.update_traces(line=dict(color="#55d6be",width=3),marker=dict(color="#a78bfa",size=7))
            fig.update_layout(**layout)
            st.plotly_chart(fig,use_container_width=True)
        st.caption("Weekly totals show delivered orders placed from 00:00 to 03:59 IST. Changes can reflect demand, customer activity and operational conditions.")
    st.markdown('<div class="heading">🔍 City-level economics</div>',unsafe_allow_html=True)
    if not city_view.empty:
        view=city_view.copy()
        for col in ["variable_margin","allocated_cost","unallocated_cost","total_contribution","cm_per_order"]:
            if col in view.columns: view[col]=view[col].map(money)
        friendly_names={"city_clean":"City","orders":"Night orders","variable_margin":"Variable margin","allocated_cost":"Allocated store cost","unallocated_cost":"Unallocated cost","total_contribution":"Total contribution","cm_per_order":"Contribution / order"}
        view=view.rename(columns=friendly_names)
        st.dataframe(styled(view),use_container_width=True,hide_index=True)
        st.caption("Note: The prepared city output allocates ₹515,200 in night-store cost to each city. Confirm this allocation against the original store-level cost model before using it for budgeting.")
        if "cm_per_order" in city_view.columns:
            worst=city_view.sort_values("cm_per_order").iloc[0]
            st.markdown(f'<div class="insight"><b>KEY BUSINESS INSIGHT</b><br>{worst["city_clean"]} is the weakest selected city at {money(worst["cm_per_order"])} contribution per night order.</div>',unsafe_allow_html=True)

with exp_tab:
    st.markdown('<div class="heading">🧪 Free-delivery experiment</div>',unsafe_allow_html=True)
    st.caption("Frequency, conversion, basket value and contribution should be considered together.")
    if not experiment.empty:
        view=experiment.copy()
        for col in ["aov","cm_per_order","cm_per_user","total_cm"]:
            if col in view.columns: view[col]=view[col].map(money)
        if "conversion_pct" in view.columns: view["conversion_pct"]=view["conversion_pct"].map(lambda x:f"{x:.2f}%")
        if "orders_per_user" in view.columns: view["orders_per_user"]=view["orders_per_user"].map(lambda x:f"{x:.3f}")
        st.dataframe(styled(view),use_container_width=True,hide_index=True)
    fp=stats.get("frequency_p"); cp=stats.get("conversion_p"); ap=stats.get("aov_diff_p_bootstrap"); mp=stats.get("cm_order_diff_p_bootstrap")
    lift_pct=((stats.get("frequency_free",0)/stats.get("frequency_control",1))-1)*100
    items=[
        ("📈 Frequency lift",f"+{lift_pct:.2f}%",f"Significant · p = {fp:.2g}" if isinstance(fp,(int,float)) else "p-value unavailable"),
        ("🛒 Conversion difference",f'{stats.get("conversion_diff_pp",0):+.2f} pp',f"Not significant · p = {cp:.3f}" if isinstance(cp,(int,float)) else "p-value unavailable"),
        ("🧾 AOV difference",money(stats.get("aov_diff",0)),f"Not significant · bootstrap p = {ap:.3f}" if isinstance(ap,(int,float)) else "p-value unavailable"),
        ("💸 CM / order difference",money(stats.get("cm_order_diff",0)),"Significant · bootstrap p < 0.001" if isinstance(mp,(int,float)) and mp<.001 else "Free delivery vs control")
    ]
    cols=st.columns(4)
    for c,(label,value,note) in zip(cols,items):
        with c: st.markdown(f'<div class="stat"><div class="stat-label">{label}</div><div class="stat-value">{value}</div><div class="stat-note">{note}</div></div>',unsafe_allow_html=True)
    if not lift.empty and {"week_start","control","free_delivery"}.issubset(lift.columns):
        st.markdown('<div class="heading">📉 Weekly order-frequency trend</div>',unsafe_allow_html=True)
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=lift.week_start,y=lift.control,mode="lines+markers",name="Control",line=dict(color="#a78bfa",width=2)))
        fig.add_trace(go.Scatter(x=lift.week_start,y=lift.free_delivery,mode="lines+markers",name="Free delivery",line=dict(color="#55d6be",width=2)))
        fig.update_layout(**layout,title="Orders per assigned user by week",
            title_font=dict(family="DM Sans",size=17,color="#fff"),
            xaxis_title="Week starting",yaxis_title="Orders per assigned user",
            legend=dict(orientation="h",y=1.12,x=1,xanchor="right",font=dict(color="#e5edff",size=12),bgcolor="rgba(11,17,32,.55)",bordercolor="rgba(120,145,180,.25)",borderwidth=1))
        st.plotly_chart(fig,use_container_width=True)
    st.markdown('<div class="warning"><b>Decision:</b> Do not scale blanket free delivery overnight. Frequency improved, but contribution per order worsened. Test a minimum basket, service fee or targeted incentive before expansion.</div>',unsafe_allow_html=True)

with answers_tab:
    st.markdown('<div class="heading">💡 Answers to the 12 business questions</div>',unsafe_allow_html=True)
    if {"question_no","business_question","answer"}.issubset(answers.columns):
        st.dataframe(styled(answers[["question_no","business_question","answer"]]),use_container_width=True,hide_index=True)

with quality_tab:
    st.markdown('<div class="heading">🛠️ Data quality & reconciliation</div>',unsafe_allow_html=True)
    if not quality.empty: st.dataframe(styled(quality),use_container_width=True,hide_index=True)
    else: st.info("No data-quality reconciliation file was found.")

st.divider()
st.markdown('<div style="text-align:center;color:#9eacc5;font-size:12px"><b>ZIPTTO · NIGHT OWL ANALYTICS</b><br>Late-night grocery delivery economics · Business intelligence project</div>',unsafe_allow_html=True)
