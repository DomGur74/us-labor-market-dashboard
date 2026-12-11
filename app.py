
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# Configure dashboard
st.set_page_config(
    page_title="Labor Market Insights",
    page_icon="📊",
    layout="wide")

# Dashboard title and subtitle
st.title("Labor Market Insights")
st.markdown(
    "Tracking employment, wages, inflation, productivity, and labor market trends across the United States.")

# Apply dashboard styling AI assisted 
st.markdown("""
<style>
    .stApp { background-color: #F8FAFC; }
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1400px; }
   .dashboard-header {
    background: linear-gradient(120deg, #17324D, #244F70);
    padding: 30px 36px 24px;
    border-radius: 14px;
    margin-bottom: 30px;
    box-shadow: 0 5px 16px rgba(15, 23, 42, 0.12); }
.dashboard-header h1 {
    color: #FFFFFF !important;
    font-size: 2.4rem;
    font-weight: 750;
    letter-spacing: -1.2px;
    margin: 12px 0 8px; }
.dashboard-header p {
    color: #DCE7F0 !important;
    font-size: 1.05rem;
    margin-bottom: 24px; }
.header-label {
    color: #B8D3E8;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 2px; }
.header-footer {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    padding-top: 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
    color: #DCE7F0;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 1px; }
    h2, h3, h2 span, h3 span { color: #102A43 !important; font-weight: 750 !important; }
    .subtitle {
        color: #64748B;
        font-size: 1.05rem;
        margin-top: 0;
        margin-bottom: 2rem; }
    p, label, strong, [data-testid="stCaptionContainer"], [data-testid="stMarkdownContainer"] { color: #263B50 !important; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE5EF;
        border-left: 4px solid #3B6F9C;
        padding: 22px 20px;
        border-radius: 10px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
        min-height: 125px; }
    div[data-testid="stMetricLabel"] {
        color: #526277;
        font-size: 0.9rem;
        font-weight: 600; }
    div[data-testid="stMetricValue"] {
        color: #17324D;
        font-size: 1.8rem;
        font-weight: 750; }
    div[data-testid="stMetricDelta"] { font-size: 0.85rem; }
    hr { border-color: #E2E8F0; }
    
    /* Increase dashboard text readability */
.stCaption, [data-testid="stCaptionContainer"] { font-size: 1.1rem !important; }
.stMarkdown p { font-size: 1.15rem !important; }
label, [data-testid="stWidgetLabel"] { font-size: 1.1rem !important; }
div[data-testid="stMetricLabel"] { font-size: 1.1rem !important; }
div[data-testid="stMetricValue"] { font-size: 2rem !important; }
[data-testid="stMetricDelta"] { font-size: 1rem !important; }
.stSelectbox div, .stDateInput input { font-size: 1.1rem !important; }

</style>
""", unsafe_allow_html=True)

# Load historical data
DATA_PATH = Path("data/labor_market_data.csv")

@st.cache_data
def load_data(path):
    data = pd.read_csv(path, parse_dates=["date"])
    data["value"] = pd.to_numeric(data["value"], errors="coerce")
    data = data.dropna(subset=["date", "value"])
    data = data.sort_values(["series_id", "date"])
    return data

# Check that the dataset exists
if not DATA_PATH.exists():
    st.error("The historical data file could not be found.")
    st.stop()

data = load_data(DATA_PATH)

# Retrieve the latest observation for each indicator
def latest_observation(indicator):
    observations = data[data["series_name"] == indicator].sort_values("date")

    if observations.empty:
        return None

    return observations.iloc[-1]

# Dashboard heading
st.markdown("""
<div class="dashboard-header">
    <div class="header-label">UNITED STATES ECONOMIC DATA</div>
    <h1>U.S. Labor Market Monitor</h1>
    <p>Tracking employment, wages, inflation, and productivity across the U.S. economy.</p>
    <div class="header-footer">
        <span>LABOR MARKET INDICATORS</span>
        <span>HISTORICAL DATA: 2022–2026</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Calculate headline indicators
unemployment = latest_observation("Unemployment Rate")
employment = latest_observation("Total Nonfarm Employment")
earnings = latest_observation("Average Hourly Earnings")
cpi = data[data["series_name"] == "Consumer Price Index"].sort_values("date")

# Find the latest CPI observation with a matching month one year earlier
inflation_rate = None
inflation_date = None

if not cpi.empty:
    for _, current_cpi in cpi.sort_values("date", ascending=False).iterrows():
        prior_cpi = cpi[
            (cpi["date"].dt.year == current_cpi["date"].year - 1) &
            (cpi["date"].dt.month == current_cpi["date"].month)]

        if not prior_cpi.empty:
            inflation_rate = (
                (current_cpi["value"] / prior_cpi.iloc[-1]["value"]) - 1
            ) * 100
            inflation_date = current_cpi["date"]
            break

# Display headline indicators
st.subheader("Labor Market at a Glance")

# Find the latest two available observations for an indicator
def get_latest_two_values(indicator):
    indicator_data = data[data["series_name"] == indicator].dropna(subset=["value"]).sort_values("date")
    if len(indicator_data) < 2:
        return None, None
    return indicator_data.iloc[-1]["value"], indicator_data.iloc[-2]["value"]

# Calculate the latest two available year-over-year CPI inflation rates
def get_latest_two_cpi_rates():
    cpi_data = data[data["series_name"] == "Consumer Price Index"].dropna(subset=["value"]).sort_values("date")
    rates = []
    for _, observation in cpi_data.iterrows():
        prior_date = observation["date"] - pd.DateOffset(years=1)
        prior_value = cpi_data.loc[cpi_data["date"] == prior_date, "value"]
        if not prior_value.empty and prior_value.iloc[0] != 0:
            rate = (observation["value"] / prior_value.iloc[0] - 1) * 100
            rates.append(rate)
    if len(rates) < 2:
        return None, None
    return rates[-1], rates[-2]

# Display a directional change pill- AI assisted 
def display_change_pill(current, previous, unit=""):
    if current is None or previous is None:
        color = "#64748B"
        background = "#E2E8F0"
        label = "No observation"
    else:
        change = current - previous
        if abs(change) < 0.000001:
            color = "#64748B"
            background = "#E2E8F0"
            label = "— No change"
        elif change > 0:
            color = "#166534"
            background = "#DCFCE7"
            label = f"▲ +{change:,.2f}{unit}"
        else:
            color = "#991B1B"
            background = "#FEE2E2"
            label = f"▼ {change:,.2f}{unit}"

    st.markdown(f'<span style="display:inline-block; padding:5px 11px; border-radius:20px; background-color:{background}; color:{color}; font-size:0.95rem; font-weight:600;">{label}</span>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    if unemployment is not None:
        st.metric(
            "Unemployment Rate",
            f"{unemployment['value']:.1f}%",
            help=f"Latest observation: {unemployment['date'].strftime('%B %Y')}")
        current, previous = get_latest_two_values("Unemployment Rate")
        display_change_pill(current, previous, " pp")
    else:
        st.metric("Unemployment Rate", "Unavailable")
        display_change_pill(None, None)

with col2:
    if employment is not None:
        st.metric(
            "Total Nonfarm Employment",
            f"{employment['value'] / 1000:,.1f}M",
            help=f"Latest observation: {employment['date'].strftime('%B %Y')}")
        current, previous = get_latest_two_values("Total Nonfarm Employment")
        display_change_pill(current / 1000 if current is not None else None, previous / 1000 if previous is not None else None, "M")
    else:
        st.metric("Total Nonfarm Employment", "Unavailable")
        display_change_pill(None, None)

with col3:
    if earnings is not None:
        st.metric(
            "Average Hourly Earnings",
            f"${earnings['value']:.2f}",
            help=f"Latest observation: {earnings['date'].strftime('%B %Y')}")
        current, previous = get_latest_two_values("Average Hourly Earnings")
        display_change_pill(current, previous, " dollars")
    else:
        st.metric("Average Hourly Earnings", "Unavailable")
        display_change_pill(None, None)

with col4:
    if inflation_rate is not None:
        st.metric(
            "CPI Inflation (12 Months)",
            f"{inflation_rate:.1f}%",
            help=f"Calculated using CPI observations through {inflation_date.strftime('%B %Y')}")
        current, previous = get_latest_two_cpi_rates()
        display_change_pill(current, previous, " pp")
    else:
        st.metric("CPI Inflation (12 Months)", "Unavailable")
        display_change_pill(None, None)
        
st.caption("Color key: Green indicates an increase; red indicates a decrease. Colors show direction of change.")

# Display data coverage
st.divider()

monthly_date = data[data["frequency"] == "Monthly"]["date"].max()
quarterly_date = data[data["frequency"] == "Quarterly"]["date"].max()

left, right = st.columns(2)

with left:
    st.caption(f"Monthly data through: {monthly_date.strftime('%B %Y')}")

with right:
    st.caption(f"Quarterly productivity data through: {quarterly_date.strftime('%B %Y')}")

st.caption(
    f"Historical coverage: {data['date'].min().strftime('%B %Y')} – "
    f"{data['date'].max().strftime('%B %Y')} | "
    f"{data['series_name'].nunique()} indicators | "
    f"{len(data):,} observations")

st.divider()



# Display historical trends
st.subheader("Historical Labor Market Trends")
st.caption("Explore how key U.S. labor market indicators have changed over time.")

# Define indicators and measurement units
indicators = [
    ("Civilian Employment", "Thousands of people"),
    ("Total Nonfarm Employment", "Thousands of jobs"),
    ("Unemployment Rate", "Percent"),
    ("Average Hourly Earnings", "Dollars per hour"),
    ("Average Weekly Hours", "Hours per week"),
    ("Consumer Price Index", "Index points"),
    ("Labor Productivity", "Percent change, annual rate")]

# Explain what each labor market indicator measures
indicator_explanations = {
    "Civilian Employment": "Measures the number of people employed in the civilian population. Changes help show whether the labor market is creating or losing jobs.",
    "Total Nonfarm Employment": "Measures the number of payroll jobs across nonfarm industries. It is a key indicator of overall employment growth and business hiring activity.",
    "Unemployment Rate": "Measures the percentage of the labor force that is unemployed and actively seeking work. An increasing rate can signal weakening labor market conditions.",
    "Average Hourly Earnings": "Tracks average hourly wages for private-sector employees. Wage growth helps indicate changes in worker earnings and potential inflationary pressure.",
    "Average Weekly Hours": "Measures the average number of hours worked per week by private-sector employees. Employers may adjust working hours before making broader hiring or staffing changes.",
    "Consumer Price Index": "Measures changes in prices paid by consumers for a basket of goods and services. Its year-over-year change provides a measure of consumer inflation.",
    "Labor Productivity": "Measures the change in output produced per hour worked. Productivity growth can support higher wages and economic growth without equivalent increases in labor costs."}

# Create independent charts for each indicator
chart_columns = st.columns(2)

for i, (indicator, unit) in enumerate(indicators):
    chart_data = data[data["series_name"] == indicator].sort_values("date").copy()
    
    with chart_columns[i % 2]:
        st.markdown(f"<h3 style='font-size: 1.6rem; text-decoration: underline; margin-bottom: 0.4rem;'>{indicator}</h3>", unsafe_allow_html=True)
        st.caption(indicator_explanations[indicator])
        st.caption(f"Measurement: {unit}")
        
        if not chart_data.empty:
            chart_min = chart_data["date"].min().date()
            chart_max = chart_data["date"].max().date()
            chart_key = indicator.lower().replace(" ", "_")
            date_key = f"{chart_key}_date_range"

            # Reset this chart to its full historical range
            if st.button("Reset date range", key=f"reset_{chart_key}"):
                if date_key in st.session_state:
                    del st.session_state[date_key]
                st.rerun()

            # Select an independent date range
            selected_range = st.date_input(
                "Select date range",
                value=(chart_min, chart_max),
                min_value=chart_min,
                max_value=chart_max,
                key=date_key)


            if len(selected_range) == 2:
                start_date, end_date = selected_range
                filtered_data = chart_data[
                    (chart_data["date"] >= pd.Timestamp(start_date)) &
                    (chart_data["date"] <= pd.Timestamp(end_date))]

                if not filtered_data.empty:
                    # Create the interactive Plotly chart
                    fig = px.line(filtered_data, x="date", y="value", markers=True, labels={"date": "Date", "value": unit})
                    fig.update_traces(line_color="#3B6F9C", marker_color="#3B6F9C")
                    fig.update_layout(height=350, font=dict(size=15, color="#334155"), xaxis=dict(title_font=dict(size=15), tickfont=dict(size=13)), yaxis=dict(title_font=dict(size=15), tickfont=dict(size=13)), margin=dict(l=10, r=10, t=20, b=10), showlegend=False, hovermode="x unified")

                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True, "scrollZoom": True})

                    # Calculate the selected-period snapshot
                    first_value = filtered_data.iloc[0]["value"]
                    last_value = filtered_data.iloc[-1]["value"]
                    absolute_change = last_value - first_value
                    percentage_change = (absolute_change / first_value * 100) if first_value != 0 else None
                    highest_value = filtered_data["value"].max()
                    lowest_value = filtered_data["value"].min()

                    st.markdown("**Selected Period Snapshot**")
                    st.caption(f"{start_date:%b %Y} to {end_date:%b %Y}")

                    snapshot_columns = st.columns(2)
                    snapshot_columns[0].metric("Starting value", f"{first_value:,.2f}{'%' if indicator == 'Labor Productivity' else ''}")
                    snapshot_columns[1].metric("Ending value", f"{last_value:,.2f}{'%' if indicator == 'Labor Productivity' else ''}")

                    snapshot_columns = st.columns(2)

                    if indicator == "Labor Productivity":
                        snapshot_columns[0].metric("Change (percentage points)", f"{absolute_change:+,.2f} pp")
                        snapshot_columns[1].metric("Relative percentage change*", f"{percentage_change:+.2f}%" if percentage_change is not None else "N/A")
                        st.caption("* Relative percentage change is calculated relative to the starting productivity growth rate.")
                    else:
                        snapshot_columns[0].metric("Absolute change", f"{absolute_change:+,.2f}")
                        snapshot_columns[1].metric("Percentage change", f"{percentage_change:+.2f}%" if percentage_change is not None else "N/A")

                    snapshot_columns = st.columns(2)
                    snapshot_columns[0].metric("Highest value", f"{highest_value:,.2f}{'%' if indicator == 'Labor Productivity' else ''}")
                    snapshot_columns[1].metric("Lowest value", f"{lowest_value:,.2f}{'%' if indicator == 'Labor Productivity' else ''}")

                else:
                    st.warning("No observations are available for the selected date range.")
            else:
                st.info("Select both a start date and an end date.")
        else:
            st.warning(f"No data available for {indicator}.")

# Display data source
st.caption("Source: U.S. Bureau of Labor Statistics (BLS). Employment figures are reported in thousands. CPI inflation is calculated as the year-over-year percentage change.")
