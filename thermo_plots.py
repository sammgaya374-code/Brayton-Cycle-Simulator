import numpy as np
import plotly.graph_objects as go
from CoolProp.CoolProp import PropsSI


def plot_ts(results):

    fluid = results["fluid"]

    T = results["temperatures"]
    P = results["pressures"]
    S = results["entropies"]
    H = results["enthalpies"]

    fig = go.Figure()

        # =====================================
    # PROCESS DIRECTION ARROWS
    # =====================================

    def add_arrow(x_start, y_start,
                  x_end, y_end, color):

        # Skip processes with coincident endpoints
        if np.isclose(x_start, x_end) and np.isclose(y_start, y_end):
            return

        fig.add_annotation(

            x=x_end,
            y=y_end,

            ax=x_start,
            ay=y_start,

            xref="x",
            yref="y",

            axref="x",
            ayref="y",

            text="",

            showarrow=True,

            arrowhead=3,
            arrowsize=1.5,
            arrowwidth=2.5,

            arrowcolor=color
        )

    # =====================================
    # CO2 SATURATION DOME
    # =====================================

    if fluid == "CO2":

        # Critical properties
        T_crit = PropsSI("Tcrit", fluid)
        P_crit = PropsSI("Pcrit", fluid)
        rho_crit = PropsSI("rhocrit", fluid)

        T_triple = PropsSI("Ttriple", fluid)

        # Saturation temperature range
        T_sat = np.linspace(
            T_triple + 0.1,
            T_crit - 0.001,
            200
        )

        # Saturated liquid entropy
        S_liquid = PropsSI(
            "S", "T", T_sat,
            "Q", 0, fluid
        ) / 1000

        # Saturated vapor entropy
        S_vapor = PropsSI(
            "S", "T", T_sat,
            "Q", 1, fluid
        ) / 1000

        # Critical entropy
        S_crit = PropsSI(
            "S", "T", T_crit,
            "D", rho_crit, fluid
        ) / 1000

        # Combine both saturation curves
        S_dome = np.concatenate([
            S_liquid,
            [S_crit],
            S_vapor[::-1]
        ])

        T_dome = np.concatenate([
            T_sat,
            [T_crit],
            T_sat[::-1]
        ]) - 273.15

        # Draw saturation dome
        fig.add_trace(go.Scatter(
            x=S_dome,
            y=T_dome,

            mode="lines",

            name="CO₂ Saturation Dome",

            line=dict(
                color="#94A3B8",
                width=2
            ),

            fill="toself",

            fillcolor="rgba(100,149,237,0.15)",

            hovertemplate=(
                "Temperature: %{y:.2f} °C<br>"
                "Entropy: %{x:.4f} kJ/kg·K"
                "<extra></extra>"
            )
        ))

        # Critical point
        fig.add_trace(go.Scatter(

            x=[S_crit],
            y=[T_crit - 273.15],

            mode="markers",

            name="Critical Point",

            marker=dict(
                size=13,
                color="#FF4D6D",
                symbol="diamond",
                line=dict(
                    color="white",
                    width=1.5
                )
            ),

            hovertemplate=(
                "<b>CO₂ Critical Point</b><br>"
                f"Temperature: {T_crit-273.15:.2f} °C<br>"
                f"Pressure: {P_crit/1e6:.3f} MPa<br>"
                f"Entropy: {S_crit:.4f} kJ/kg·K"
                "<extra></extra>"
            )
        ))

    # =====================================
    # CONSTANT PRESSURE PROCESS FUNCTION
    # =====================================

    def isobar(start, end, color, name):

        pressure = P[start] * 1e6

        enthalpy = np.linspace(
            H[start] * 1000,
            H[end] * 1000,
            100
        )

        temperatures = []
        entropies = []

        for h in enthalpy:

            temp = PropsSI(
                "T", "P", pressure, "H", h, fluid
            )

            entropy = PropsSI(
                "S", "P", pressure, "H", h, fluid
            )

            temperatures.append(temp - 273.15)
            entropies.append(entropy / 1000)

        fig.add_trace(go.Scatter(
            x=entropies,
            y=temperatures,
            mode="lines",
            name=name,
            line=dict(color=color, width=3),
            hovertemplate=(
                "Temperature: %{y:.2f} °C<br>"
                "Entropy: %{x:.4f} kJ/kg·K"
                "<extra></extra>"
            )
        ))

                # Direction arrow along the process curve









        add_arrow(
            entropies[45],
            temperatures[45],
            entropies[55],
            temperatures[55],
            color
        )

    # =====================================
    # COMPRESSOR
    # =====================================

    fig.add_trace(go.Scatter(
        x=[S[0], S[1]],
        y=[T[0], T[1]],
        mode="lines",
        name="1–2 Compression",
        line=dict(color="#00DFFF", width=3)
    ))


    # Compressor direction arrow

    add_arrow(
        S[0] + 0.25 * (S[1] - S[0]),
        T[0] + 0.25 * (T[1] - T[0]),

        S[0] + 0.70 * (S[1] - S[0]),
        T[0] + 0.70 * (T[1] - T[0]),

        "#00DFFF"
    )

    # Recuperator cold side

    isobar(
        1, 2,
        "#34D399",
        "2–3 Recuperative Heating"
    )

    # External heater

    isobar(
        2, 3,
        "#FF4545",
        "3–4 External Heating"
    )

    # =====================================
    # TURBINE
    # =====================================

    fig.add_trace(go.Scatter(
        x=[S[3], S[4]],
        y=[T[3], T[4]],
        mode="lines",
        name="4–5 Expansion",
        line=dict(color="#FF8C00", width=3)
    ))

    # Turbine direction arrow

    add_arrow(
        S[3] + 0.30 * (S[4] - S[3]),
        T[3] + 0.30 * (T[4] - T[3]),

        S[3] + 0.65 * (S[4] - S[3]),
        T[3] + 0.65 * (T[4] - T[3]),

        "#FF8C00"
    )


    # Recuperator hot side

    isobar(
        4, 5,
        "#FACC15",
        "5–6 Recuperative Cooling"
    )

    # External cooler

    isobar(
        5, 0,
        "#338BFF",
        "6–1 External Cooling"
    )

    # =====================================
    # ISENTROPIC COMPRESSION
    # =====================================

    T2s = PropsSI(
        "T",
        "P", P[1] * 1e6,
        "S", S[0] * 1000,
        fluid
    ) - 273.15

    fig.add_trace(go.Scatter(
        x=[S[0], S[0]],
        y=[T[0], T2s],
        mode="lines",
        name="Isentropic Compression",
        line=dict(
            color="#CBD5E1",
            width=2,
            dash="dash"
        )
    ))

    # =====================================
    # ISENTROPIC EXPANSION
    # =====================================

    T5s = PropsSI(
        "T",
        "P", P[4] * 1e6,
        "S", S[3] * 1000,
        fluid
    ) - 273.15

    fig.add_trace(go.Scatter(
        x=[S[3], S[3]],
        y=[T[3], T5s],
        mode="lines",
        name="Isentropic Expansion",
        line=dict(
            color="#CBD5E1",
            width=2,
            dash="dash"
        )
    ))

    # =====================================
    # THERMODYNAMIC STATE POINTS
    # =====================================

    fig.add_trace(go.Scatter(
        x=S,
        y=T,
        mode="markers+text",

                cliponaxis=False,

        text=["1", "2", "3", "4", "5", "6"],

        textposition=[
            "bottom right",
            "top left",
            "top left",
            "top center",
            "middle right",
            "bottom right"
        ],

        marker=dict(
            size=11,
            color="#FFFFFF",
            line=dict(
                color="#0F172A",
                width=2
            )
        ),

        textfont=dict(
            size=16,
            color="#FFFFFF"
        ),

        customdata=np.column_stack((P, H)),

        hovertemplate=(
            "<b>State %{text}</b><br>"
            "Temperature: %{y:.2f} °C<br>"
            "Entropy: %{x:.4f} kJ/kg·K<br>"
            "Pressure: %{customdata[0]:.2f} MPa<br>"
            "Enthalpy: %{customdata[1]:.2f} kJ/kg"
            "<extra></extra>"
        ),

        name="State Points"
    ))

    # =====================================
    # GRAPH APPEARANCE
    # =====================================

    fig.update_layout(

              title=dict(
            text=f"Temperature–Entropy Diagram | {fluid}",
            x=0.5,
            xanchor="center",
            font=dict(
                size=24,
                color="#F1F5F9"
            )
        ),

        xaxis_title="Specific Entropy (kJ/kg·K)",

        yaxis_title="Temperature (°C)",

        template="plotly_dark",

        height=800,

        paper_bgcolor="#101820",

        plot_bgcolor="#101820",

        font=dict(
            family="Arial",
            size=14,
            color="#E2E8F0"
        ),

                legend=dict(
            orientation="h",
            y=-0.30,
            x=0.5,
            xanchor="center",
            font=dict(size=13)
        ),

        margin=dict(
            l=80,
            r=80,
            t=100,
            b=170
        ),

        hovermode="closest"
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#263746",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#263746",
        zeroline=False
    )

    return fig


def plot_ph(results):

    fluid = results["fluid"]

    T = results["temperatures"]
    P = results["pressures"]
    S = results["entropies"]
    H = results["enthalpies"]

    fig = go.Figure()

    # =====================================
    # CO2 SATURATION DOME
    # =====================================

    if fluid == "CO2":

        T_crit = PropsSI("Tcrit", fluid)
        P_crit = PropsSI("Pcrit", fluid)
        rho_crit = PropsSI("rhocrit", fluid)
        T_triple = PropsSI("Ttriple", fluid)

        T_sat = np.linspace(
            T_triple + 0.1,
            T_crit - 0.001,
            200
        )

        P_sat = PropsSI(
            "P", "T", T_sat,
            "Q", 0, fluid
        ) / 1e6

        H_liquid = PropsSI(
            "H", "T", T_sat,
            "Q", 0, fluid
        ) / 1000

        H_vapor = PropsSI(
            "H", "T", T_sat,
            "Q", 1, fluid
        ) / 1000

        H_crit = PropsSI(
            "H", "T", T_crit,
            "D", rho_crit, fluid
        ) / 1000

        H_dome = np.concatenate([
            H_liquid,
            [H_crit],
            H_vapor[::-1]
        ])

        P_dome = np.concatenate([
            P_sat,
            [P_crit / 1e6],
            P_sat[::-1]
        ])

        fig.add_trace(go.Scatter(
            x=H_dome,
            y=P_dome,
            mode="lines",
            name="CO₂ Saturation Dome",

            line=dict(
                color="#94A3B8",
                width=2
            ),

            fill="toself",
            fillcolor="rgba(100,149,237,0.15)",

            hovertemplate=(
                "Enthalpy: %{x:.2f} kJ/kg<br>"
                "Pressure: %{y:.3f} MPa"
                "<extra></extra>"
            )
        ))

        # Critical point

        fig.add_trace(go.Scatter(
            x=[H_crit],
            y=[P_crit / 1e6],
            mode="markers",
            name="Critical Point",

            marker=dict(
                size=13,
                color="#FF4D6D",
                symbol="diamond"
            ),

            hovertemplate=(
                "Critical Point<br>"
                "Enthalpy: %{x:.2f} kJ/kg<br>"
                "Pressure: %{y:.3f} MPa"
                "<extra></extra>"
            )
        ))

    # =====================================
    # PROCESS FUNCTION
    # =====================================

    def process(start, end, color, name):

        fig.add_trace(go.Scatter(

            x=[H[start], H[end]],
            y=[P[start], P[end]],

            mode="lines",
            name=name,

            line=dict(
                color=color,
                width=3
            ),

            hovertemplate=(
                "Enthalpy: %{x:.2f} kJ/kg<br>"
                "Pressure: %{y:.2f} MPa"
                "<extra></extra>"
            )
        ))

        # Directional arrows

        if (np.isclose(H[start], H[end])
                and np.isclose(P[start], P[end])):
            return

        fig.add_annotation(

            x=H[start] + 0.55 * (H[end] - H[start]),
            y=P[start] + 0.55 * (P[end] - P[start]),

            ax=H[start] + 0.42 * (H[end] - H[start]),
            ay=P[start] + 0.42 * (P[end] - P[start]),

            xref="x",
            yref="y",

            axref="x",
            ayref="y",

            text="",
            showarrow=True,

            arrowhead=3,
            arrowsize=1.5,
            arrowwidth=2.5,
            arrowcolor=color
        )

    # =====================================
    # SIX THERMODYNAMIC PROCESSES
    # =====================================

    process(
        0, 1, "#00DFFF",
        "1–2 Compression"
    )

    process(
        1, 2, "#34D399",
        "2–3 Recuperative Heating"
    )

    process(
        2, 3, "#FF4545",
        "3–4 External Heating"
    )

    process(
        3, 4, "#FF8C00",
        "4–5 Expansion"
    )

    process(
        4, 5, "#FACC15",
        "5–6 Recuperative Cooling"
    )

    process(
        5, 0, "#338BFF",
        "6–1 External Cooling"
    )

    # =====================================
    # ISENTROPIC REFERENCE CURVES
    # =====================================

    def isentropic(start, end, name):

        pressure = np.linspace(
            P[start] * 1e6,
            P[end] * 1e6,
            100
        )

        enthalpy = PropsSI(
            "H", "P", pressure,
            "S", S[start] * 1000,
            fluid
        ) / 1000

        fig.add_trace(go.Scatter(
            x=enthalpy,
            y=pressure / 1e6,

            mode="lines",
            name=name,

            line=dict(
                color="#CBD5E1",
                width=2,
                dash="dash"
            )
        ))

    isentropic(0, 1, "Isentropic Compression")
    isentropic(3, 4, "Isentropic Expansion")

    # =====================================
    # STATE POINTS
    # =====================================

    fig.add_trace(go.Scatter(

        x=H,
        y=P,

        mode="markers+text",

        text=["1", "2", "3", "4", "5", "6"],

        textposition=[
            "bottom left",
            "top left",
            "top center",
            "top right",
            "bottom right",
            "top center"
        ],

        marker=dict(
            size=11,
            color="#FFFFFF",
            line=dict(
                color="#0F172A",
                width=2
            )
        ),

        textfont=dict(
            size=16,
            color="white"
        ),

        customdata=np.column_stack((T, S)),

        hovertemplate=(
            "<b>State %{text}</b><br>"
            "Enthalpy: %{x:.3f} kJ/kg<br>"
            "Pressure: %{y:.2f} MPa<br>"
            "Temperature: %{customdata[0]:.2f} °C<br>"
            "Entropy: %{customdata[1]:.4f} kJ/kg·K"
            "<extra></extra>"
        ),

        name="State Points"
    ))

    # =====================================
    # GRAPH APPEARANCE
    # =====================================

    fig.update_layout(

        title=dict(
            text=f"Pressure–Enthalpy Diagram | {fluid}",
            x=0.5,
            xanchor="center",
            font=dict(
                size=24,
                color="#F1F5F9"
            )
        ),

        xaxis_title="Specific Enthalpy (kJ/kg)",
        yaxis_title="Pressure (MPa)",

        template="plotly_dark",

        height=800,

        paper_bgcolor="#101820",
        plot_bgcolor="#101820",

        font=dict(
            family="Arial",
            size=14,
            color="#E2E8F0"
        ),

        legend=dict(
            orientation="h",
            y=-0.20,
            x=0
        ),

        margin=dict(
            l=80,
            r=80,
            t=100,
            b=170
        ),

        hovermode="closest"
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#263746",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#263746",
        zeroline=False,
        range=[0, max(P) * 1.15]
    )
    return fig


def plot_recuperator(results):

    # Extract recuperator properties

    X = results["heat_fraction"]

    T_hot = results["hot_profile"]
    T_cold = results["cold_profile"]

    DT_min = results["DT_min"]

    pinch_x = results["pinch_location"]
    pinch_hot = results["pinch_hot"]
    pinch_cold = results["pinch_cold"]

    fig = go.Figure()

    # =====================================
    # COLD STREAM
    # =====================================

    fig.add_trace(go.Scatter(

        x=X,
        y=T_cold,

        mode="lines",

        name="Cold Stream (2 → 3)",

        line=dict(
            color="#00BFFF",
            width=4
        ),

        hovertemplate=(
            "Heat transfer: %{x:.1f}%<br>"
            "Cold temperature: %{y:.2f} °C"
            "<extra></extra>"
        )
    ))

    # =====================================
    # HOT STREAM
    # =====================================

    fig.add_trace(go.Scatter(

        x=X,
        y=T_hot,

        mode="lines",

        name="Hot Stream (5 → 6)",

        line=dict(
            color="#FF5733",
            width=4
        ),

        fill="tonexty",

        fillcolor="rgba(255,150,50,0.10)",

        hovertemplate=(
            "Heat transfer: %{x:.1f}%<br>"
            "Hot temperature: %{y:.2f} °C"
            "<extra></extra>"
        )
    ))

    # =====================================
    # PINCH POINT
    # =====================================

    fig.add_trace(go.Scatter(

        x=[pinch_x, pinch_x],

        y=[pinch_cold, pinch_hot],

        mode="lines+markers",

        name="Minimum Temperature Difference",

        line=dict(
            color="#FACC15",
            width=3,
            dash="dash"
        ),

        marker=dict(
            size=11,
            color="#FACC15"
        ),

        hovertemplate=(
            f"Minimum ΔT: {DT_min:.2f} K"
            "<extra></extra>"
        )
    ))

    # Pinch point annotation

    fig.add_annotation(

        x=pinch_x,

        y=(pinch_hot + pinch_cold) / 2,

        text=f"ΔTmin = {DT_min:.2f} K",

        showarrow=True,

        arrowhead=2,
        arrowwidth=2,
        arrowcolor="#FACC15",

        ax=110 if pinch_x <= 50 else -110,
        ay=-60,

        font=dict(
            size=15,
            color="#FACC15"
        ),

        bgcolor="#1E293B",
        bordercolor="#FACC15",
        borderwidth=1,
        borderpad=7
    )

    # =====================================
    # ENDPOINT TEMPERATURES
    # =====================================

    fig.add_trace(go.Scatter(

        x=[0, 100, 0, 100],

        y=[
            T_cold[0],
            T_cold[-1],
            T_hot[0],
            T_hot[-1]
        ],

        mode="markers+text",

        text=[
            "State 2",
            "State 3",
            "State 6",
            "State 5"
        ],

        textposition=[
            "bottom right",
            "bottom left",
            "top right",
            "top left"
        ],

        cliponaxis=False,

        marker=dict(
            size=10,
            color="white"
        ),

        textfont=dict(
            size=15,
            color="white"
        ),

        showlegend=False,

        hovertemplate=(
            "%{text}<br>"
            "Temperature: %{y:.2f} °C"
            "<extra></extra>"
        )
    ))

    # =====================================
    # FLOW DIRECTION ARROWS
    # =====================================

    # Cold stream flows left to right

    fig.add_annotation(

        x=X[55],
        y=T_cold[55],

        ax=X[45],
        ay=T_cold[45],

        xref="x",
        yref="y",

        axref="x",
        ayref="y",

        text="",
        showarrow=True,

        arrowhead=3,
        arrowsize=1.5,
        arrowwidth=3,
        arrowcolor="#00BFFF"
    )

    # Hot stream flows right to left

    fig.add_annotation(

        x=X[45],
        y=T_hot[45],

        ax=X[55],
        ay=T_hot[55],

        xref="x",
        yref="y",

        axref="x",
        ayref="y",

        text="",
        showarrow=True,

        arrowhead=3,
        arrowsize=1.5,
        arrowwidth=3,
        arrowcolor="#FF5733"
    )

    # =====================================
    # GRAPH APPEARANCE
    # =====================================

    fig.update_layout(

        title=dict(
            text="Counterflow Recuperator Temperature Profile",
            x=0.5,
            xanchor="center",
            font=dict(size=23)
        ),

        xaxis_title="Cumulative Heat Transfer (%)",

        yaxis_title="Temperature (°C)",

        template="plotly_dark",

        height=700,

        paper_bgcolor="#101820",

        plot_bgcolor="#101820",

        font=dict(
            family="Arial",
            size=14,
            color="#E2E8F0"
        ),

        legend=dict(
            orientation="h",
            y=-0.22,
            x=0.5,
            xanchor="center"
        ),

        margin=dict(
            l=80,
            r=80,
            t=100,
            b=150
        ),

        hovermode="x unified"
    )

    fig.update_xaxes(
        range=[-5, 105],
        dtick=10,
        showgrid=True,
        gridcolor="#263746",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#263746",
        zeroline=False
    )

    return fig

def plot_sankey(results):

    Q_in = results["heat_input"]
    Q_out = results["heat_rejection"]
    W_net = results["net_power"]

    efficiency = results["efficiency"]

    if W_net < 0 or Q_out < 0:
        raise ValueError(
            "Sankey diagram requires positive power "
            "output and heat rejection."
        )

    fig = go.Figure(go.Sankey(

        arrangement="fixed",

        valueformat=".3f",
        valuesuffix=" MW",

        node=dict(

            pad=35,
            thickness=25,

            line=dict(
                color="#CBD5E1",
                width=1
            ),

            label=[
                f"Heat Input<br>{Q_in:.3f} MW",

                "Brayton Cycle",

                f"Net Mechanical Power<br>"
                f"{W_net:.3f} MW ({efficiency:.2f}%)",

                f"Heat Rejection<br>"
                f"{Q_out:.3f} MW ({100-efficiency:.2f}%)"
            ],

            color=[
                "#FF5733",
                "#94A3B8",
                "#34D399",
                "#38BDF8"
            ],

            x=[0.02, 0.45, 0.97, 0.97],

            y=[0.50, 0.50, 0.22, 0.72]
        ),

        link=dict(

            source=[0, 1, 1],

            target=[1, 2, 3],

            value=[
                Q_in,
                W_net,
                Q_out
            ],

            color=[
                "rgba(255,87,51,0.45)",
                "rgba(52,211,153,0.55)",
                "rgba(56,189,248,0.45)"
            ],

            hovertemplate=(
                "%{source.label} → %{target.label}"
                "<br>Energy Transfer: %{value:.3f} MW"
                "<extra></extra>"
            )
        )
    ))

    fig.update_layout(

        title=dict(
            text="Brayton Cycle Energy Balance",
            x=0.5,
            xanchor="center",
            font=dict(size=24)
        ),

        font=dict(
            family="Arial",
            size=15,
            color="#FFFFFF"
        ),

        paper_bgcolor="#101820",

        plot_bgcolor="#101820",

        height=550,

        margin=dict(
            l=40,
            r=40,
            t=100,
            b=60
        )
    )

    return fig
