import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

NAVY, TEAL = "#1f3a93", "#1a938a"
st.set_page_config(page_title="Marketing Campaign Performance Dashboard", layout="wide")


@st.cache_data(show_spinner="Loading data...")
def load_data():
    df = pd.read_excel(Path(__file__).parent / "marketing_campaign_clean.xlsx")
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Conversions"] = df["Clicks"] * df["Conversion_Rate"]  # estimate
    return df


def chart(fig, height=330):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      legend=dict(orientation="h", y=1.12, x=0))
    st.plotly_chart(fig)


data = load_data()
st.title("Marketing campaign performance dashboard")
st.caption("ROI, channel comparison and engagement trends")

# ---------- Filters ----------
f1, f2, f3, f4 = st.columns([3, 1, 1, 1])
ctype = f1.radio("Campaign type", ["All"] + sorted(data.Campaign_Type.unique()), horizontal=True)
location = f2.selectbox("Location", ["All"] + sorted(data.Location.unique()))
company = f3.selectbox("Company", ["All"] + sorted(data.Company.unique()))
dedupe = f4.toggle("Remove duplicates", value=True)

base = data.drop_duplicates(subset=[c for c in data.columns if c != "S_No"]) if dedupe else data
df = base
for col, val in [("Campaign_Type", ctype), ("Location", location), ("Company", company)]:
    if val != "All":
        df = df[df[col] == val]
if df.empty:
    st.warning("No campaigns match these filters. Change a filter to see results.")
    st.stop()

# ---------- KPI cards ----------
ctr = df.Clicks.sum() / df.Impressions.sum()
k = st.columns(5)
k[0].metric("Total acquisition cost", f"${df.Acquisition_Cost.sum()/1e6:,.1f}M", border=True)
k[1].metric("Average ROI", f"{df.ROI.mean():.2f}x", f"{df.ROI.mean()-base.ROI.mean():+.2f} vs all", border=True)
k[2].metric("Avg conversion rate", f"{df.Conversion_Rate.mean():.2%}",
            f"{(df.Conversion_Rate.mean()-base.Conversion_Rate.mean())*100:+.2f} pts vs all", border=True)
k[3].metric("Clicks / CTR", f"{df.Clicks.sum()/1e6:,.2f}M / {ctr:.2%}", border=True)
k[4].metric("Avg engagement score", f"{df.Engagement_Score.mean():.2f} / 10", border=True)

ch = df.groupby("Channel_Used").agg(Cost=("Acquisition_Cost", "sum"), ROI=("ROI", "mean"),
                                    Conversion=("Conversion_Rate", "mean")).reset_index()
monthly = df.groupby("Month").agg(Engagement=("Engagement_Score", "mean"), Clicks=("Clicks", "sum")).reset_index()

left, right = st.columns(2)
with left.container(border=True):
    st.subheader("ROI vs acquisition cost by channel")
    s = ch.sort_values("Cost", ascending=False)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=s.Channel_Used, y=s.Cost, name="Acquisition cost ($)", marker_color=NAVY)
    fig.add_scatter(x=s.Channel_Used, y=s.ROI, name="Average ROI", mode="lines+markers+text",
                    text=s.ROI.map("{:.2f}x".format), textposition="top center",
                    line_color=TEAL, secondary_y=True)
    fig.update_yaxes(range=[0, s.ROI.max() * 1.25], secondary_y=True, showgrid=False)
    chart(fig)
with right.container(border=True):
    st.subheader("Customer engagement trend")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_scatter(x=monthly.Month, y=monthly.Engagement, name="Avg engagement score", line_color=TEAL)
    fig.add_scatter(x=monthly.Month, y=monthly.Clicks, name="Clicks", line_color=NAVY, secondary_y=True)
    fig.update_yaxes(range=[0, 10], secondary_y=False)
    fig.update_yaxes(rangemode="tozero", secondary_y=True, showgrid=False)
    chart(fig)

left, right = st.columns([2, 3])
with left.container(border=True):
    st.subheader("Conversion rate by channel")
    s = ch.sort_values("Conversion")
    fig = px.bar(s, x="Conversion", y="Channel_Used", orientation="h",
                 text=s.Conversion.map("{:.2%}".format), color_discrete_sequence=[TEAL])
    fig.update_layout(xaxis_tickformat=".0%", yaxis_title=None)
    chart(fig)
with right.container(border=True):
    st.subheader("Campaign detail (top 100 by ROI)")
    cols = ["Company", "Campaign_Type", "Channel_Used", "Duration", "Clicks",
            "Acquisition_Cost", "Conversion_Rate", "ROI"]
    top = df.sort_values(["ROI", "Conversion_Rate"], ascending=False).head(100)[cols]
    st.dataframe(top, hide_index=True, height=330, column_config={
        "Duration": st.column_config.NumberColumn("Duration", format="%d days"),
        "Acquisition_Cost": st.column_config.ProgressColumn("Acquisition cost", format="$%d", max_value=20000),
        "Conversion_Rate": st.column_config.NumberColumn("Conversion rate", format="percent"),
        "ROI": st.column_config.NumberColumn("ROI", format="%.2fx")})

# ---------- Additions beyond the reference picture ----------
a, b, c = st.columns(3)
with a.container(border=True):
    st.subheader("Sales funnel")
    chart(go.Figure(go.Funnel(y=["Impressions", "Clicks", "Est. conversions"],
                              x=[df.Impressions.sum(), df.Clicks.sum(), df.Conversions.sum()],
                              textinfo="value+percent initial", marker_color=NAVY)))
with b.container(border=True):
    st.subheader("Conversion by channel and location")
    pv = df.pivot_table(index="Channel_Used", columns="Location", values="Conversion_Rate") * 100
    chart(px.imshow(pv.round(2), text_auto=".2f", color_continuous_scale="Teal", aspect="auto",
                    labels=dict(color="Conv. %")))
with c.container(border=True):
    st.subheader("ROI by customer segment")
    seg = df.groupby("Customer_Segment").ROI.mean().sort_values()
    fig = px.bar(x=seg.values, y=seg.index, orientation="h", text=seg.map("{:.2f}x".format),
                 color_discrete_sequence=[NAVY])
    fig.update_layout(xaxis_title="Average ROI", yaxis_title=None)
    chart(fig)

st.subheader("Business insights and recommendations")
for label, col, metric, fmt in [
        ("Campaign type by ROI", "Campaign_Type", "ROI", "{:.2f}x"),
        ("Channel by conversion rate", "Channel_Used", "Conversion_Rate", "{:.2%}"),
        ("Audience by engagement", "Target_Audience", "Engagement_Score", "{:.2f}"),
        ("Month by engagement", "Month", "Engagement_Score", "{:.2f}")]:
    g = df.groupby(col)[metric].mean().sort_values(ascending=False)
    if len(g) > 1:
        gap = (g.iloc[0] - g.iloc[-1]) / g.iloc[-1]
        note = "too small to act on" if gap < 0.05 else "worth testing further"
        st.markdown(f"- **{label}:** {g.index[0]} is highest ({fmt.format(g.iloc[0])}), "
                    f"{gap:.1%} above the lowest. This gap is {note}.")
st.markdown("- **Next steps:** A/B test ads and landing pages, and track cost per conversion "
            f"(currently ${df.Acquisition_Cost.sum()/df.Conversions.sum():,.0f}).")

# ---------- Reports (monthly report uses SQLite) ----------
st.subheader("Download reports")
con = sqlite3.connect(":memory:")
df[["Month", "Acquisition_Cost", "ROI", "Conversion_Rate", "Clicks", "Impressions",
    "Engagement_Score"]].to_sql("campaigns", con, index=False)
report = pd.read_sql("""SELECT Month, COUNT(*) AS Campaigns, SUM(Acquisition_Cost) AS Cost,
    ROUND(AVG(ROI), 2) AS Avg_ROI, ROUND(AVG(Conversion_Rate) * 100, 2) AS Conversion_Pct,
    SUM(Clicks) AS Clicks, SUM(Impressions) AS Impressions,
    ROUND(AVG(Engagement_Score), 2) AS Engagement
    FROM campaigns GROUP BY Month ORDER BY Month""", con)
con.close()
summary = df.groupby(["Campaign_Type", "Channel_Used"])[["ROI", "Conversion_Rate", "Engagement_Score"]].mean().round(4)
d1, d2, d3 = st.columns(3)
d1.download_button("Monthly analytics report", report.to_csv(index=False), "monthly_report.csv")
d2.download_button("Marketing summary", summary.to_csv(), "marketing_summary.csv")
d3.download_button("Top 100 campaign report", top.to_csv(index=False), "campaign_report.csv")
