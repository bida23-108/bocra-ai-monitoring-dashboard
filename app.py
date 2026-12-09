from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="BOCRA | AI Monitoring",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent / "streamlit_data"

@st.cache_data
def load_data():
    alerts = pd.read_csv(DATA_DIR / "alerts.csv")
    exceptions = pd.read_csv(DATA_DIR / "data_quality_exceptions.csv")
    relationships = pd.read_csv(DATA_DIR / "exception_alert_relationships.csv")
    with open(DATA_DIR / "summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    return alerts, exceptions, relationships, summary

alerts, exceptions, relationships, summary = load_data()

# Consistent display formatting
for frame, cols in [
    (alerts, ["Alert_ID", "Domain", "Period", "Indicator", "Priority", "Review_Status"]),
    (exceptions, ["Exception_ID", "Domain", "Period", "Issue", "Severity", "Status"]),
]:
    for col in cols:
        if col in frame.columns:
            frame[col] = frame[col].fillna("Not specified").astype(str)

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
[data-testid="stMetric"] {background: rgba(120,120,120,.07); padding: 14px 16px; border-radius: 10px;}
.small-muted {color: #8b929c; font-size: .88rem;}
h1, h2, h3 {letter-spacing: -.02em;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📡 BOCRA")
st.sidebar.caption("Telecommunications Market Monitoring")
page = st.sidebar.radio(
    "Navigate",
    ["Executive Overview", "Alerts Analysis", "Data Quality", "Verification Tracking", "Methodology & Limitations"],
)
st.sidebar.divider()
st.sidebar.caption("CET3008 · Intelligent Prototype")
st.sidebar.caption("Results-only deployment · Precomputed research outputs")

st.title("AI Monitoring Dashboard")
st.caption("Explainable monitoring of unusual telecommunications indicators in Botswana")

if page == "Executive Overview":
    st.subheader("Executive Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total alerts", len(alerts))
    c2.metric("Critical alerts", int((alerts["Priority"] == "Critical").sum()))
    c3.metric("High-priority alerts", int((alerts["Priority"] == "High").sum()))
    c4.metric("Data-quality exceptions", len(exceptions))

    c5, c6, c7 = st.columns(3)
    c5.metric("Pending alert verification", int((alerts["Review_Status"] == "Pending verification").sum()))
    c6.metric("Linked exceptions", int(relationships["Alert_ID"].notna().sum()))
    c7.metric("Unlinked exceptions", int(relationships["Alert_ID"].isna().sum()))

    left, right = st.columns(2)
    with left:
        priority_order = ["Critical", "High", "Medium", "Low"]
        p = alerts["Priority"].value_counts().reindex(priority_order, fill_value=0).rename_axis("Priority").reset_index(name="Alerts")
        fig = px.bar(p, x="Priority", y="Alerts", title="Alerts by priority", category_orders={"Priority": priority_order}, text="Alerts")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of alerts")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        d = alerts["Domain"].value_counts().rename_axis("Domain").reset_index(name="Alerts")
        fig = px.bar(d, x="Alerts", y="Domain", orientation="h", title="Alerts by monitoring domain", text="Alerts")
        fig.update_layout(yaxis={"categoryorder":"total ascending"}, xaxis_title="Number of alerts", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Alerts requiring attention")
    top = alerts.copy()
    top["_rank"] = top["Priority"].map({"Critical": 0, "High": 1, "Medium": 2, "Low": 3}).fillna(9)
    top = top.sort_values(["_rank", "Review_Priority_Score"], ascending=[True, False])
    st.dataframe(top[["Alert_ID","Domain","Period","Indicator","Priority","Review_Status"]], use_container_width=True, hide_index=True)
    st.info("A monitoring alert is a signal for analyst review. It is not, by itself, proof of a source-data error, competition concern, regulatory breach or anti-competitive conduct.")

elif page == "Alerts Analysis":
    st.subheader("Alerts Analysis")
    a, b, c = st.columns(3)
    domains = sorted(alerts["Domain"].unique())
    priorities = ["Critical", "High", "Medium", "Low"]
    selected_domains = a.multiselect("Monitoring domain", domains, default=domains)
    selected_priorities = b.multiselect("Priority", priorities, default=priorities)
    statuses = sorted(alerts["Review_Status"].unique())
    selected_status = c.multiselect("Review status", statuses, default=statuses)
    filtered = alerts[
        alerts["Domain"].isin(selected_domains)
        & alerts["Priority"].isin(selected_priorities)
        & alerts["Review_Status"].isin(selected_status)
    ].copy()
    st.caption(f"Showing {len(filtered)} of {len(alerts)} alerts")
    st.dataframe(filtered[[
        "Alert_ID","Domain","Period","Indicator","Observed_Value","Priority",
        "Review_Status","Review_Priority_Score"
    ]], use_container_width=True, hide_index=True)

    st.markdown("#### Inspect an alert")
    selected_id = st.selectbox("Select alert", filtered["Alert_ID"].tolist() if not filtered.empty else [])
    if selected_id:
        row = filtered.loc[filtered["Alert_ID"] == selected_id].iloc[0]
        st.markdown(f"**{row['Indicator']} · {row['Period']}**")
        x1, x2, x3 = st.columns(3)
        x1.metric("Priority", row["Priority"])
        x2.metric("Review score", row["Review_Priority_Score"])
        x3.metric("Observed value", str(row["Observed_Value"]))
        st.markdown("**Explanation**")
        st.write(row["Explanation"])
        st.markdown("**Recommended verification action**")
        st.write(row["Recommended_Verification_Action"])
        st.markdown("**Limitation**")
        st.write(row["Limitation"])
        if pd.notna(row.get("Source_Verification_Note")) and str(row.get("Source_Verification_Note")).strip():
            st.markdown("**Source verification note**")
            st.write(row["Source_Verification_Note"])
        refs = str(row.get("Data_Quality_References", "")).strip()
        if refs and refs.lower() != "nan":
            st.caption(f"Related data-quality reference(s): {refs}")

elif page == "Data Quality":
    st.subheader("Data Quality Register")
    c1, c2, c3 = st.columns(3)
    severities = sorted(exceptions["Severity"].unique())
    selected_severity = c1.multiselect("Severity", severities, default=severities)
    domains = sorted(exceptions["Domain"].unique())
    selected_domain = c2.multiselect("Domain", domains, default=domains)
    statuses = sorted(exceptions["Status"].unique())
    selected_status = c3.multiselect("Status", statuses, default=statuses)
    filtered = exceptions[
        exceptions["Severity"].isin(selected_severity)
        & exceptions["Domain"].isin(selected_domain)
        & exceptions["Status"].isin(selected_status)
    ]
    st.caption(f"Showing {len(filtered)} of {len(exceptions)} exceptions")
    st.dataframe(filtered[["Exception_ID","Domain","Period","Issue","Severity","Status"]], use_container_width=True, hide_index=True)
    st.markdown("#### Exception details")
    selected = st.selectbox("Select exception", filtered["Exception_ID"].tolist() if not filtered.empty else [])
    if selected:
        row = filtered.loc[filtered["Exception_ID"] == selected].iloc[0]
        st.markdown(f"**{row['Issue']}**")
        st.write("**Evidence**")
        st.write(row["Evidence"])
        st.write("**Required action**")
        st.write(row["Required_Action"])
        linked = relationships[relationships["Exception_ID"].astype(str) == str(selected)]
        st.write("**Alert relationship**")
        if not linked.empty and linked["Alert_ID"].notna().any():
            st.dataframe(linked, use_container_width=True, hide_index=True)
        elif not linked.empty:
            st.caption("No exact alert link is recorded in the exported relationship table. This does not establish that no contextual relationship exists.")
        else:
            st.caption("No relationship record is available.")

    sev = exceptions["Severity"].value_counts().rename_axis("Severity").reset_index(name="Exceptions")
    fig = px.bar(sev, x="Severity", y="Exceptions", title="Exceptions by severity", text="Exceptions")
    st.plotly_chart(fig, use_container_width=True)

elif page == "Verification Tracking":
    st.subheader("Verification Tracking")
    st.markdown("This view separates alert review status from exception status and preserves the relationship table as exported.")
    left, right = st.columns(2)
    with left:
        st.markdown("#### Alert review status")
        status_counts = alerts["Review_Status"].value_counts().rename_axis("Review status").reset_index(name="Records")
        fig = px.pie(status_counts, names="Review status", values="Records", title="Alert review status")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("#### Exception verification status")
        exception_counts = exceptions["Status"].value_counts().rename_axis("Status").reset_index(name="Records")
        fig = px.bar(exception_counts, x="Records", y="Status", orientation="h", title="Exception status")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Alert-to-exception relationships")
    st.dataframe(relationships, use_container_width=True, hide_index=True)
    linked = int(relationships["Alert_ID"].notna().sum())
    unlinked = int(relationships["Alert_ID"].isna().sum())
    l, u = st.columns(2)
    l.metric("Linked exception records", linked)
    u.metric("Unlinked exception records", unlinked)
    st.warning("Unlinked records are retained rather than forcing unsupported matches. Exact-period matching can leave multi-quarter ranges or differently labelled periods unmatched.")

elif page == "Methodology & Limitations":
    st.subheader("Methodology & Limitations")
    st.markdown("""
### Project purpose
The prototype explores explainable monitoring of unusual telecommunications traffic movements and selected competition indicators in Botswana.

### Analytical methods represented in the research notebook
- Isolation Forest for multivariate anomaly detection.
- Median Absolute Deviation (MAD) as a robust univariate reference method.
- Local Outlier Factor (LOF) as a local-density benchmark.
- Chronological hold-out and expanding-window evaluation.
- Sensitivity analysis, feature ablation and case-level explanations.

### Interpretation
The dataset does not contain verified ground-truth anomaly labels. Method agreement and stability are therefore not equivalent to ground-truth accuracy. A flag indicates an observation that warrants review, not proof of an error or anti-competitive conduct.

### Data and scope limitations
- BOCRA data is aggregated, limiting operator-level attribution where disaggregated data is unavailable.
- Reporting gaps and methodology changes may affect longitudinal comparisons.
- Some workbook and published-report figures require reconciliation.
- Tariff and bundle comparisons may not capture every service condition.
- Competition indicators such as HHI are descriptive and depend on market definition and share precision.
- Human source verification and regulatory context remain necessary.

### Deployment design
This Streamlit application is a results-only presentation layer over precomputed research outputs. It does not accept new datasets, retrain models or generate fresh anomaly predictions. The research notebook remains the primary record of data preparation, modelling and evaluation.
""")
    st.info("For assessment evidence, use the notebook to explain the CRISP-DM workflow and model development. Use this website to demonstrate how the completed results can be explored interactively.")
