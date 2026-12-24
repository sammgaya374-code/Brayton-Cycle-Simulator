import streamlit as st
import pandas as pd
from parametric import parametric_study, plot_parametric

from thermodynamics import brayton_cycle
from cycle_diagram import draw_cycle
from thermo_plots import (
    plot_ts,
    plot_ph,
    plot_recuperator,
    plot_sankey
)

# Website configuration
st.set_page_config(
    page_title="Brayton Cycle Simulator",
    page_icon="⚙️",
    layout="wide"
)

# Website title
st.title("Recuperated Brayton Cycle Simulator")

st.caption("Thermodynamic Modeling and Performance Analysis")

st.divider()

# ========================================
# SIDEBAR - OPERATING CONDITIONS
# ========================================

st.sidebar.title("Operating Conditions")

fluid = st.sidebar.selectbox(
    "Working Fluid",
    ["CO2", "Air", "Nitrogen", "Helium"]
)

m_dot = st.sidebar.number_input(
    "Mass Flow Rate (kg/s)",
    min_value=0.1,
    value=74.213,
    step=1.0,
    format="%.3f"
)

# Compressor settings

st.sidebar.subheader("Compressor")

T1 = st.sidebar.number_input(
    "Inlet Temperature (°C)",
    value=35.0
)

P1 = st.sidebar.number_input(
    "Inlet Pressure (MPa)",
    min_value=0.01,
    value=8.0,
    step=0.1
)

P2 = st.sidebar.number_input(
    "Outlet Pressure (MPa)",
    min_value=0.01,
    value=25.0,
    step=0.5
)

eta_c = st.sidebar.slider(
    "Compressor Efficiency (%)",
    50, 100, 85
)

# Turbine settings

st.sidebar.subheader("Turbine")

T4 = st.sidebar.number_input(
    "Turbine Inlet Temperature (°C)",
    value=700.0,
    step=10.0
)

eta_t = st.sidebar.slider(
    "Turbine Efficiency (%)",
    50, 100, 90
)

# Recuperator settings

st.sidebar.subheader("Recuperator")

epsilon = st.sidebar.slider(
    "Effectiveness (%)",
    0, 100, 90
)

DT_required = st.sidebar.number_input(
    "Minimum Temperature Difference (K)",
    min_value=0.0,
    value=10.0
)

# ========================================
# RUN THERMODYNAMIC MODEL
# ========================================

try:
    results = brayton_cycle(
        fluid=fluid,
        T1_C=T1,
        P1_MPa=P1,
        P2_MPa=P2,
        T4_C=T4,
        eta_c=eta_c/100,
        eta_t=eta_t/100,
        epsilon=epsilon/100,
        m_dot=m_dot,
        DT_required=DT_required
    )

except ValueError as error:
    st.error(str(error))
    st.stop()


# ========================================
# INTERACTIVE CYCLE DIAGRAM
# ========================================

st.subheader("Cycle Simulation")

draw_cycle(results)

st.divider()


# ========================================
# PERFORMANCE DASHBOARD
# ========================================

st.subheader("System Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Net Power Output",
    f"{results['net_power']:.3f} MW"
)

col2.metric(
    "Thermal Efficiency",
    f"{results['efficiency']:.2f} %"
)

col3.metric(
    "Net Specific Work",
    f"{results['net_work']:.2f} kJ/kg"
)

col4.metric(
    "Pressure Ratio",
    f"{results['pressure_ratio']:.3f}"
)

st.divider()

# ========================================
# COMPONENT PERFORMANCE
# ========================================

st.subheader("Component Performance")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Compressor Power",
    f"{results['compressor_power']:.3f} MW"
)

col2.metric(
    "Turbine Power",
    f"{results['turbine_power']:.3f} MW"
)

col3.metric(
    "Back Work Ratio",
    f"{results['back_work_ratio']:.2f} %"
)

col1.metric(
    "Heat Input",
    f"{results['heat_input']:.3f} MW"
)

col2.metric(
    "Heat Rejection",
    f"{results['heat_rejection']:.3f} MW"
)

col3.metric(
    "Heat Recovered",
    f"{results['heat_recovered']:.3f} MW"
)

st.divider()

# ========================================
# THERMODYNAMIC ANALYSIS
# ========================================

st.subheader("Thermodynamic Analysis")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "T–s Diagram",
    "P–h Diagram",
    "Recuperator Analysis",
    "Energy Balance",
    "Parametric Analysis"
])

# Temperature-Entropy Diagram

with tab1:

    try:

        fig_ts = plot_ts(results)

        st.plotly_chart(
            fig_ts,
            width="stretch",
            theme=None
        )

        st.caption(
            "Temperature–Entropy Diagram | "
            "Dashed lines represent isentropic processes."
        )

    except ValueError as error:

        st.error(f"T–s diagram error: {error}")


# Pressure-Enthalpy Diagram

with tab2:

    try:

        fig_ph = plot_ph(results)

        st.plotly_chart(
            fig_ph,
            width="stretch",
            theme=None
        )

        st.caption(
            "Pressure–Enthalpy Diagram | "
            "Horizontal lines represent constant-pressure "
            "heat transfer. Dashed lines represent "
            "isentropic processes."
        )

    except ValueError as error:

        st.error(f"P–h diagram error: {error}")

st.caption(
    "Actual compressor and turbine paths are "
    "illustrative connections between calculated endpoints."
)

st.divider()

# ========================================
# RECUPERATOR ANALYSIS
# ========================================

with tab3:

    if results["heat_recovered"] <= 0:

        st.info("Recuperator is currently inactive.")

    else:

        # Performance indicators

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Effectiveness",
            f"{results['effectiveness']:.1f} %"
        )

        col2.metric(
            "Heat Recovered",
            f"{results['heat_recovered']:.3f} MW"
        )

        col3.metric(
            "Minimum ΔT",
            f"{results['DT_min']:.2f} K"
        )

        col4.metric(
            "Pinch Location",
            f"{results['pinch_location']:.1f} %"
        )

        # Temperature profile

        fig_recup = plot_recuperator(results)

        st.plotly_chart(
            fig_recup,
            width="stretch",
            theme=None
        )

        # Design validation

        if results["DT_min"] >= results["DT_required"]:

            st.success(
                f"Design constraint satisfied. "
                f"Minimum ΔT = {results['DT_min']:.2f} K"
            )

        else:

            st.error(
                "Minimum temperature approach violated. "
                "Reduce recuperator effectiveness."
            )

        st.caption(
            "The horizontal axis represents cumulative "
            "heat transfer from the cold-stream inlet. "
            "The two streams flow in opposite directions."
        )

# ========================================
# ENERGY BALANCE
# ========================================

with tab4:

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "External Heat Input",
        f"{results['heat_input']:.3f} MW"
    )

    col2.metric(
        "Useful Mechanical Power",
        f"{results['net_power']:.3f} MW"
    )

    col3.metric(
        "Heat Rejection",
        f"{results['heat_rejection']:.3f} MW"
    )

    try:

        fig_sankey = plot_sankey(results)

        st.plotly_chart(
            fig_sankey,
            width="stretch",
            theme=None
        )

    except ValueError as error:

        st.warning(str(error))

    st.subheader("Internal Energy Transfers")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Turbine Power",
        f"{results['turbine_power']:.3f} MW"
    )

    col2.metric(
        "Compressor Consumption",
        f"{results['compressor_power']:.3f} MW"
    )

    col3.metric(
        "Recuperator Heat Recovery",
        f"{results['heat_recovered']:.3f} MW"
    )

    st.divider()

    st.subheader("First Law Verification")

    st.latex(
        r"\dot{Q}_{in} - \dot{Q}_{out} "
        r"= \dot{W}_{net}"
    )

    st.write(
        f"{results['heat_input']:.3f} MW − "
        f"{results['heat_rejection']:.3f} MW = "
        f"{results['net_power']:.3f} MW"
    )

    if abs(results["energy_error"]) < 1:

        st.success(
            "Energy balance satisfied."
        )

    else:

        st.error(
            "Energy balance discrepancy detected."
        )  

# ========================================
# PARAMETRIC ANALYSIS
# ========================================

with tab5:

    st.subheader("Parametric Analysis")

    st.caption(
        "Investigate the influence of operating "
        "conditions on cycle performance."
    )

    # Independent variables and default ranges

    variables = {

        "Compressor Inlet Temperature (°C)":
            ("T1_C", 32.0, 60.0),

        "Compressor Inlet Pressure (MPa)":
            ("P1_MPa", 7.5, 15.0),

        "Compressor Outlet Pressure (MPa)":
            ("P2_MPa", 10.0, 35.0),

        "Turbine Inlet Temperature (°C)":
            ("T4_C", 400.0, 800.0),

        "Compressor Efficiency (%)":
            ("eta_c", 60.0, 100.0),

        "Turbine Efficiency (%)":
            ("eta_t", 60.0, 100.0),

        "Recuperator Effectiveness (%)":
            ("epsilon", 0.0, 100.0),

        "Mass Flow Rate (kg/s)":
            ("m_dot", 10.0, 150.0)
    }

    # Dependent variables

    outputs = [

        "Thermal Efficiency (%)",
        "Net Power (MW)",
        "Compressor Power (MW)",
        "Turbine Power (MW)",
        "Heat Input (MW)",
        "Heat Rejection (MW)",
        "Heat Recovered (MW)",
        "Net Specific Work (kJ/kg)",
        "Back Work Ratio (%)",
        "Pressure Ratio",
        "Minimum Temperature Difference (K)"
    ]

    col1, col2 = st.columns(2)

    with col1:

        x_label = st.selectbox(
            "Independent Variable",
            list(variables.keys()),
            index=2
        )

    with col2:

        y_label = st.selectbox(
            "Dependent Variable",
            outputs
        )

    variable, default_min, default_max = variables[x_label]

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        minimum = st.number_input(
            "Minimum Value",
            value=default_min,
            key=f"min_{variable}"
        )

    with col2:

        maximum = st.number_input(
            "Maximum Value",
            value=default_max,
            key=f"max_{variable}"
        )

    with col3:

        points = st.number_input(
            "Simulation Points",
            min_value=5,
            max_value=200,
            value=30,
            step=5
        )

    with col4:

        objective = st.selectbox(
            "Objective",
            ["Maximize", "Minimize"]
        )

    # Current operating conditions

    base_inputs = {

        "fluid": fluid,

        "T1_C": T1,

        "P1_MPa": P1,

        "P2_MPa": P2,

        "T4_C": T4,

        "eta_c": eta_c / 100,

        "eta_t": eta_t / 100,

        "epsilon": epsilon / 100,

        "m_dot": m_dot,

        "DT_required": DT_required
    }

    # Run simulations

    if st.button(
        "Run Parametric Study",
        type="primary"
    ):

        if minimum >= maximum:

            st.error(
                "Maximum must be greater than minimum."
            )

        else:

            with st.spinner(
                "Running thermodynamic simulations..."
            ):

                data = parametric_study(
                    base_inputs,
                    variable,
                    minimum,
                    maximum,
                    points
                )

            valid_count = int(data["Valid"].sum())

            if (
                y_label not in data.columns
                or not (
                    data["Valid"] & data[y_label].notna()
                ).any()
            ):

                st.error(
                    "No valid operating points found "
                    "for the selected output."
                )

                st.dataframe(data)

            else:

                fig_parametric, best = plot_parametric(
                    data,
                    x_label,
                    y_label,
                    objective
                )

                # Performance indicators

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Valid Simulations",
                    f"{valid_count} / {points}"
                )

                col2.metric(
                    f"Best {x_label}",
                    f"{best['Input']:.3f}"
                )

                col3.metric(
                    y_label,
                    f"{best[y_label]:.3f}"
                )

                # Display graph

                st.plotly_chart(
                    fig_parametric,
                    width="stretch",
                    theme=None
                )

                if valid_count < points:

                    st.warning(
                        f"{points-valid_count} operating "
                        "points were excluded."
                    )

                with st.expander(
                    "View Simulation Results"
                ):

                    st.dataframe(
                        data.round(4),
                        hide_index=True
                    )

# ========================================
# STATE PROPERTIES TABLE
# ========================================

st.subheader("Thermodynamic State Properties")

state_table = pd.DataFrame({
    "State": [1, 2, 3, 4, 5, 6],

    "Location": [
        "Compressor Inlet",
        "Compressor Outlet",
        "Recuperator Cold Outlet",
        "Turbine Inlet",
        "Turbine Outlet",
        "Recuperator Hot Outlet"
    ],

    "Temperature (°C)": results["temperatures"],
    "Pressure (MPa)": results["pressures"],
    "Enthalpy (kJ/kg)": results["enthalpies"],
    "Entropy (kJ/kg·K)": results["entropies"]
})

st.dataframe(
    state_table.round(3),
    hide_index=True
)

st.divider()

# ========================================
# SYSTEM VALIDATION
# ========================================

st.subheader("System Validation")

if results["heat_recovered"] == 0:
    st.info("Recuperator is inactive.")

elif results["recuperator_valid"]:
    st.success(
        f"Minimum temperature difference: "
        f"{results['DT_min']:.2f} K"
    )

else:
    st.error(
        "Minimum temperature difference violated. "
        "Reduce recuperator effectiveness."
    )

if abs(results["energy_error"]) < 1:
    st.success("Energy balance satisfied.")
else:
    st.warning("Energy balance error detected.")

if results["net_power"] <= 0:
    st.warning("The cycle is consuming net power.")

st.divider()

st.caption("Developed by Samwel Mgaya @2026 | Mechanical Engineering")