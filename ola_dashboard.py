import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ola Rides Dashboard",
    page_icon="🚖",
    layout="wide"
)

st.title("🚖 Ola Rides Analytics Dashboard")
st.markdown("---")

# ─── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("Ola_Data_Cleaned")
    df["date"] = pd.to_datetime(df["date"])
    df["day"] = df["date"].dt.day
    df["weekday"] = df["date"].dt.day_name()
    df["hour"] = pd.to_datetime(df["time"], format="%H:%M:%S", errors="coerce").dt.hour
    df["driver_ratings"] = pd.to_numeric(df["driver_ratings"], errors="coerce")
    df["customer_rating"] = pd.to_numeric(df["customer_rating"], errors="coerce")
    df["ride_distance"] = pd.to_numeric(df["ride_distance"], errors="coerce")
    df["booking_value"] = pd.to_numeric(df["booking_value"], errors="coerce")
    return df

df = load_data()

# ─── Sidebar Filters ───────────────────────────────────────────────────────────
st.sidebar.header("🔍 Filters")

vehicle_options = ["All"] + sorted(df["vehicle_type"].dropna().unique().tolist())
selected_vehicle = st.sidebar.selectbox("Vehicle Type", vehicle_options)

status_options = ["All"] + sorted(df["booking_status"].dropna().unique().tolist())
selected_status = st.sidebar.selectbox("Booking Status", status_options)

payment_options = ["All"] + sorted(df["payment_method"].dropna().unique().tolist())
selected_payment = st.sidebar.selectbox("Payment Method", payment_options)

# Apply filters
filtered = df.copy()
if selected_vehicle != "All":
    filtered = filtered[filtered["vehicle_type"] == selected_vehicle]
if selected_status != "All":
    filtered = filtered[filtered["booking_status"] == selected_status]
if selected_payment != "All":
    filtered = filtered[filtered["payment_method"] == selected_payment]

# ─── KPI Cards ─────────────────────────────────────────────────────────────────
st.subheader("📊 Key Metrics")
k1, k2, k3, k4, k5 = st.columns(5)

total_bookings = len(filtered)
total_revenue = filtered["booking_value"].sum()
avg_distance = filtered["ride_distance"].mean()
avg_driver_rating = filtered["driver_ratings"].mean()
success_rate = (filtered["booking_status"] == "Success").mean() * 100

k1.metric("Total Bookings", f"{total_bookings:,}")
k2.metric("Total Revenue (₹)", f"₹{total_revenue:,.0f}")
k3.metric("Avg Ride Distance", f"{avg_distance:.1f} km")
k4.metric("Avg Driver Rating", f"{avg_driver_rating:.2f} ⭐")
k5.metric("Success Rate", f"{success_rate:.1f}%")

st.markdown("---")

# ─── Row 1: Booking Status + Vehicle Type ──────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📌 Booking Status Distribution")
    status_counts = filtered["booking_status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    fig1 = px.pie(status_counts, names="Status", values="Count",
                  color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
    fig1.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("🚗 Rides by Vehicle Type")
    vehicle_counts = filtered["vehicle_type"].value_counts().reset_index()
    vehicle_counts.columns = ["Vehicle", "Count"]
    fig2 = px.bar(vehicle_counts, x="Vehicle", y="Count",
                  color="Vehicle", color_discrete_sequence=px.colors.qualitative.Pastel,
                  text="Count")
    fig2.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig2.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of Rides")
    st.plotly_chart(fig2, use_container_width=True)

# ─── Row 2: Daily Trend + Hourly Distribution ──────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("📅 Daily Booking Trend")
    daily = filtered.groupby("day").size().reset_index(name="Bookings")
    fig3 = px.line(daily, x="day", y="Bookings", markers=True,
                   color_discrete_sequence=["#636EFA"])
    fig3.update_layout(xaxis_title="Day of Month (July 2024)", yaxis_title="Number of Bookings")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("⏰ Rides by Hour of Day")
    hourly = filtered.groupby("hour").size().reset_index(name="Rides")
    fig4 = px.bar(hourly, x="hour", y="Rides",
                  color="Rides", color_continuous_scale="Blues")
    fig4.update_layout(xaxis_title="Hour (24H)", yaxis_title="Number of Rides", coloraxis_showscale=False)
    st.plotly_chart(fig4, use_container_width=True)

# ─── Row 3: Revenue by Vehicle + Payment Method ────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("💰 Revenue by Vehicle Type")
    rev_vehicle = filtered.groupby("vehicle_type")["booking_value"].sum().reset_index()
    rev_vehicle.columns = ["Vehicle", "Revenue"]
    rev_vehicle = rev_vehicle.sort_values("Revenue", ascending=True)
    fig5 = px.bar(rev_vehicle, x="Revenue", y="Vehicle", orientation="h",
                  color="Revenue", color_continuous_scale="Greens", text="Revenue")
    fig5.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")
    fig5.update_layout(coloraxis_showscale=False, xaxis_title="Total Revenue (₹)", yaxis_title="")
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    st.subheader("💳 Payment Method Breakdown")
    pay_counts = filtered["payment_method"].value_counts().reset_index()
    pay_counts.columns = ["Method", "Count"]
    fig6 = px.pie(pay_counts, names="Method", values="Count",
                  color_discrete_sequence=px.colors.qualitative.Set3, hole=0.35)
    fig6.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig6, use_container_width=True)

# ─── Row 4: Ratings ────────────────────────────────────────────────────────────
col7, col8 = st.columns(2)

with col7:
    st.subheader("⭐ Driver Ratings Distribution")
    driver_rat = filtered["driver_ratings"].dropna()
    fig7 = px.histogram(driver_rat, nbins=20, color_discrete_sequence=["#FFA15A"])
    fig7.update_layout(xaxis_title="Driver Rating", yaxis_title="Count", bargap=0.05)
    st.plotly_chart(fig7, use_container_width=True)

with col8:
    st.subheader("⭐ Customer Ratings Distribution")
    cust_rat = filtered["customer_rating"].dropna()
    fig8 = px.histogram(cust_rat, nbins=20, color_discrete_sequence=["#19D3F3"])
    fig8.update_layout(xaxis_title="Customer Rating", yaxis_title="Count", bargap=0.05)
    st.plotly_chart(fig8, use_container_width=True)

# ─── Row 5: Cancellations ──────────────────────────────────────────────────────
st.subheader("❌ Cancellation Analysis")
col9, col10 = st.columns(2)

with col9:
    cust_cancel = filtered[filtered["canceled_rides_by_customer"] != "Not Cancelled"]
    if len(cust_cancel) > 0:
        cc = cust_cancel["canceled_rides_by_customer"].value_counts().reset_index()
        cc.columns = ["Reason", "Count"]
        fig9 = px.bar(cc, x="Reason", y="Count", color="Count",
                      color_continuous_scale="Reds", title="Cancelled by Customer - Reasons")
        fig9.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig9, use_container_width=True)
    else:
        st.info("No customer cancellations in selected filters.")

with col10:
    driver_cancel = filtered[filtered["canceled_rides_by_driver"] != "Not Cancelled"]
    if len(driver_cancel) > 0:
        dc = driver_cancel["canceled_rides_by_driver"].value_counts().reset_index()
        dc.columns = ["Reason", "Count"]
        fig10 = px.bar(dc, x="Reason", y="Count", color="Count",
                       color_continuous_scale="Oranges", title="Cancelled by Driver - Reasons")
        fig10.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig10, use_container_width=True)
    else:
        st.info("No driver cancellations in selected filters.")

# ─── Row 6: Top Pickup Locations ───────────────────────────────────────────────
st.subheader("📍 Top 10 Pickup Locations")
top_pickups = filtered["pickup_location"].value_counts().head(10).reset_index()
top_pickups.columns = ["Location", "Rides"]
fig11 = px.bar(top_pickups, x="Rides", y="Location", orientation="h",
               color="Rides", color_continuous_scale="Purples", text="Rides")
fig11.update_traces(texttemplate="%{text:,}", textposition="outside")
fig11.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
st.plotly_chart(fig11, use_container_width=True)

# ─── Raw Data ──────────────────────────────────────────────────────────────────
st.markdown("---")
with st.expander("🗃️ View Raw Data"):
    st.dataframe(filtered.head(500), use_container_width=True)
    st.caption(f"Showing first 500 of {len(filtered):,} rows")
