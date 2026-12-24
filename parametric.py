import numpy as np
import pandas as pd
import plotly.graph_objects as go

from thermodynamics import brayton_cycle


def parametric_study(
    base_inputs,
    variable,
    minimum,
    maximum,
    points
):

    # Generate operating conditions

    values = np.linspace(
        minimum,
        maximum,
        points
    )

    study_results = []

    # Run simulations

    for value in values:

        inputs = base_inputs.copy()

        # Convert percentage inputs to decimals

        if variable in ["eta_c", "eta_t", "epsilon"]:

            inputs[variable] = value / 100

        else:

            inputs[variable] = value

        try:

            result = brayton_cycle(**inputs)

            valid = (
                result["recuperator_valid"]
                and result["net_power"] > 0
                and result["heat_rejection"] >= 0
                and abs(result["energy_error"]) < 1
            )

            study_results.append({

                "Input": value,

                "Thermal Efficiency (%)":
                    result["efficiency"],

                "Net Power (MW)":
                    result["net_power"],

                "Compressor Power (MW)":
                    result["compressor_power"],

                "Turbine Power (MW)":
                    result["turbine_power"],

                "Heat Input (MW)":
                    result["heat_input"],

                "Heat Rejection (MW)":
                    result["heat_rejection"],

                "Heat Recovered (MW)":
                    result["heat_recovered"],

                "Net Specific Work (kJ/kg)":
                    result["net_work"],

                "Back Work Ratio (%)":
                    result["back_work_ratio"],

                "Pressure Ratio":
                    result["pressure_ratio"],

                "Minimum Temperature Difference (K)":
                    result["DT_min"]
                    if result["heat_recovered"] > 0
                    else np.nan,

                "Valid": valid,

                "Status": "Valid" if valid
                          else "Constraint violation"

            })

        except (ValueError, ZeroDivisionError) as error:

            study_results.append({

                "Input": value,
                "Valid": False,
                "Status": str(error)

            })

    return pd.DataFrame(study_results)

def plot_parametric(
    data,
    x_label,
    y_label,
    objective
):

    fig = go.Figure()

    valid_data = data[
        data["Valid"] & data[y_label].notna()
    ]

    # Performance curve

    fig.add_trace(go.Scatter(

        x=data["Input"],

        y=data[y_label].where(data["Valid"]),

        mode="lines+markers",

        name=y_label,

        line=dict(
            color="#00D4FF",
            width=3
        ),

        marker=dict(
            size=6,
            color="#00D4FF"
        ),

        connectgaps=False,

        hovertemplate=(
            x_label + ": %{x:.3f}<br>" +
            y_label + ": %{y:.3f}"
            "<extra></extra>"
        )
    ))

    # Identify best sampled operating condition

    if objective == "Maximize":

        best_index = valid_data[y_label].idxmax()

    else:

        best_index = valid_data[y_label].idxmin()

    best = valid_data.loc[best_index]

    # Highlight best point

    fig.add_trace(go.Scatter(

        x=[best["Input"]],
        y=[best[y_label]],

        mode="markers",

        name="Best Sampled Point",

        marker=dict(
            size=16,
            color="#34D399",
            symbol="diamond",

            line=dict(
                color="white",
                width=2
            )
        ),

        hovertemplate=(
            "<b>Best Sampled Point</b><br>" +
            x_label + ": %{x:.3f}<br>" +
            y_label + ": %{y:.3f}"
            "<extra></extra>"
        )
    ))

    # Graph appearance

    fig.update_layout(

        title=dict(
            text=f"{y_label} vs. {x_label}",
            x=0.5,
            xanchor="center",
            font=dict(size=22)
        ),

        xaxis_title=x_label,
        yaxis_title=y_label,

        template="plotly_dark",

        height=600,

        paper_bgcolor="#101820",
        plot_bgcolor="#101820",

        font=dict(
            family="Arial",
            size=14,
            color="#E2E8F0"
        ),

        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.25
        ),

        margin=dict(
            l=80,
            r=60,
            t=90,
            b=130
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

    return fig, best