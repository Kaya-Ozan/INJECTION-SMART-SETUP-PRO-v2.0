# ===============================================================
# INJECTION SMART SETUP PRO v2.0
# Professional Streamlit App for PP Thin Wall Injection Molding
# Author: Ozan_Kaya
# Run with: streamlit run app.py
# ===============================================================

import streamlit as st
import pandas as pd
import math

# ------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------
st.set_page_config(
    page_title="Injection Smart Setup Pro",
    page_icon="⚙️",
    layout="wide"
)

# ------------------------------------------------
# STYLE
# ------------------------------------------------
st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
.metric-box {
    background: white;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.08);
}
h1, h2, h3 {
    color: #1f2937;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------
# TITLE
# ------------------------------------------------
st.title("⚙️ Injection Smart Setup Pro")
st.caption("Professional Process Parameter Recommender for PP Thin Wall Packaging")

st.divider()

# ------------------------------------------------
# SIDEBAR INPUTS
# ------------------------------------------------
st.sidebar.header("Input Parameters")

tonnage = st.sidebar.number_input("Machine Tonnage (Ton)", 50, 1000, 160)
screw = st.sidebar.number_input("Screw Diameter (mm)", 20, 120, 45)
part_weight = st.sidebar.number_input("Part Weight (g)", 0.5, 500.0, 12.0)
cavity = st.sidebar.number_input("Number of Cavities", 1, 64, 4)
wall = st.sidebar.number_input("Wall Thickness (mm)", 0.30, 5.00, 0.55)
mfi = st.sidebar.number_input("PP Melt Flow Index (MFI)", 1.0, 150.0, 70.0)

product = st.sidebar.selectbox(
    "Product Type",
    ["Cup", "Lid", "Tray", "Container", "Custom"]
)

run = st.sidebar.button("Generate Parameters")

# ------------------------------------------------
# ENGINE
# ------------------------------------------------
def calculate():

    total_shot = part_weight * cavity * 1.08

    # Melt temp
    if mfi >= 70:
        melt = 220
    elif mfi >= 40:
        melt = 230
    else:
        melt = 240

    zone1 = melt - 30
    zone2 = melt - 15
    zone3 = melt - 5
    nozzle = melt

    # Fill time
    if wall <= 0.50:
        fill = 0.25
    elif wall <= 0.70:
        fill = 0.35
    elif wall <= 1.00:
        fill = 0.55
    else:
        fill = 0.80

    # Speed
    if wall <= 0.55:
        speed = 92
    elif wall <= 0.80:
        speed = 80
    else:
        speed = 65

    # Hold
    hold_pressure = round(0.45 * tonnage * 10)
    hold_time = round(1 + wall * 1.2, 2)

    # Cooling
    cooling = round((wall**2) * 5.2, 2)

    # RPM
    if mfi > 60:
        rpm = 80
    elif mfi > 30:
        rpm = 65
    else:
        rpm = 50

    # Back pressure
    if mfi > 60:
        bp = 5
    elif mfi > 30:
        bp = 7
    else:
        bp = 10

    cycle = round(fill + hold_time + cooling + 0.8, 2)

    clamp_req = round((part_weight * cavity * 1.8) * 0.0035, 1)

    warnings = []

    if tonnage < clamp_req:
        warnings.append("Machine tonnage may be insufficient.")

    if wall < 0.55 and mfi < 40:
        warnings.append("Low MFI may cause short shot.")

    if mfi > 75:
        warnings.append("High MFI may increase flash risk.")

    if cavity >= 8:
        warnings.append("Flow balance check recommended.")

    return {
        "total_shot": total_shot,
        "zone1": zone1,
        "zone2": zone2,
        "zone3": zone3,
        "nozzle": nozzle,
        "fill": fill,
        "speed": speed,
        "hold_pressure": hold_pressure,
        "hold_time": hold_time,
        "cooling": cooling,
        "rpm": rpm,
        "bp": bp,
        "cycle": cycle,
        "clamp": clamp_req,
        "warnings": warnings
    }

# ------------------------------------------------
# MAIN OUTPUT
# ------------------------------------------------
if run:

    r = calculate()

    st.success("Recommended parameters generated successfully.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Estimated Cycle Time", f"{r['cycle']} sec")
    col2.metric("Injection Speed", f"{r['speed']} %")
    col3.metric("Hold Pressure", f"{r['hold_pressure']} bar")
    col4.metric("Cooling Time", f"{r['cooling']} sec")

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("🔥 Barrel Temperature Profile")

        temp_df = pd.DataFrame({
            "Zone": ["Zone 1", "Zone 2", "Zone 3", "Nozzle"],
            "Temperature (°C)": [r["zone1"], r["zone2"], r["zone3"], r["nozzle"]]
        })

        st.dataframe(temp_df, use_container_width=True)

    with c2:
        st.subheader("⚙️ Plasticizing Parameters")

        plast_df = pd.DataFrame({
            "Parameter": ["Screw RPM", "Back Pressure", "Total Shot"],
            "Value": [r["rpm"], f"{r['bp']} bar", f"{r['total_shot']:.2f} g"]
        })

        st.dataframe(plast_df, use_container_width=True)

    st.divider()

    st.subheader("📊 Process Summary")

    summary = pd.DataFrame({
        "Parameter": [
            "Product Type",
            "Machine Tonnage",
            "Wall Thickness",
            "PP MFI",
            "Required Clamp Force"
        ],
        "Value": [
            product,
            f"{tonnage} Ton",
            f"{wall} mm",
            mfi,
            f"{r['clamp']} Ton"
        ]
    })

    st.dataframe(summary, use_container_width=True)

    st.divider()

    st.subheader("⚠️ Engineering Notes")

    if r["warnings"]:
        for w in r["warnings"]:
            st.warning(w)
    else:
        st.info("No major process risks detected.")

else:
    st.info("Enter inputs from sidebar and click Generate Parameters.")