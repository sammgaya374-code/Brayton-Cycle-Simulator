from CoolProp.CoolProp import PropsSI


def brayton_cycle(
    fluid,
    T1_C,
    P1_MPa,
    P2_MPa,
    T4_C,
    eta_c,
    eta_t,
    epsilon,
    m_dot,
    DT_required=10
):

    # Unit conversions
    T1 = T1_C + 273.15
    T4 = T4_C + 273.15

    P1 = P1_MPa * 1e6
    P2 = P2_MPa * 1e6

    # Input validation
    if P2 <= P1 or P1 <= 0:
        raise ValueError("Check compressor pressures.")

    if not 0 < eta_c <= 1 or not 0 < eta_t <= 1:
        raise ValueError("Invalid component efficiency.")

    if not 0 <= epsilon <= 1:
        raise ValueError("Invalid recuperator effectiveness.")

    if m_dot <= 0:
        raise ValueError("Mass flow rate must be positive.")

    # STATE 1 - Compressor inlet

    h1 = PropsSI("H", "T", T1, "P", P1, fluid)
    s1 = PropsSI("S", "T", T1, "P", P1, fluid)

    # STATE 2 - Compressor outlet

    h2s = PropsSI("H", "P", P2, "S", s1, fluid)

    h2 = h1 + (h2s - h1) / eta_c

    T2 = PropsSI("T", "P", P2, "H", h2, fluid)
    s2 = PropsSI("S", "P", P2, "H", h2, fluid)

    w_c = h2 - h1
    W_c = m_dot * w_c

    # STATE 4 - Turbine inlet

    P4 = P2

    h4 = PropsSI("H", "T", T4, "P", P4, fluid)
    s4 = PropsSI("S", "T", T4, "P", P4, fluid)

    # STATE 5 - Turbine outlet

    P5 = P1

    h5s = PropsSI("H", "P", P5, "S", s4, fluid)

    h5 = h4 - eta_t * (h4 - h5s)

    T5 = PropsSI("T", "P", P5, "H", h5, fluid)
    s5 = PropsSI("S", "P", P5, "H", h5, fluid)

    w_t = h4 - h5
    W_t = m_dot * w_t

    # RECUPERATOR

    P3 = P2
    P6 = P5

    h3_max = PropsSI("H", "T", T5, "P", P3, fluid)
    h6_min = PropsSI("H", "T", T2, "P", P6, fluid)

    q_max_cold = h3_max - h2
    q_max_hot = h5 - h6_min

    q_max = max(0, min(q_max_cold, q_max_hot))

    q_recup = epsilon * q_max
    Q_recup = m_dot * q_recup

    # STATE 3 - Cold outlet

    h3 = h2 + q_recup

    T3 = PropsSI("T", "P", P3, "H", h3, fluid)
    s3 = PropsSI("S", "P", P3, "H", h3, fluid)

    # STATE 6 - Hot outlet

    h6 = h5 - q_recup

    T6 = PropsSI("T", "P", P6, "H", h6, fluid)
    s6 = PropsSI("S", "P", P6, "H", h6, fluid)

    # Minimum temperature difference

        # =====================================
    # RECUPERATOR TEMPERATURE PROFILE
    # =====================================

    DT_values = []
    T_hot_profile = []
    T_cold_profile = []
    heat_fraction = []

    for i in range(101):

        fraction = i / 100

        # Local enthalpies
        h_cold = h2 + fraction * q_recup
        h_hot = h6 + fraction * q_recup

        # Local temperatures
        T_cold = PropsSI(
            "T", "P", P2, "H", h_cold, fluid
        )

        T_hot = PropsSI(
            "T", "P", P5, "H", h_hot, fluid
        )

        # Store temperature profiles
        T_cold_profile.append(T_cold - 273.15)
        T_hot_profile.append(T_hot - 273.15)

        # Cumulative heat transfer percentage
        heat_fraction.append(fraction * 100)

        # Local temperature difference
        DT_values.append(T_hot - T_cold)

    # Minimum temperature difference
    DT_min = min(DT_values)

    # Pinch point location
    pinch_index = DT_values.index(DT_min)

    pinch_location = heat_fraction[pinch_index]

    # Temperatures at pinch point
    pinch_hot = T_hot_profile[pinch_index]
    pinch_cold = T_cold_profile[pinch_index]

    # HEATER AND COOLER

    Q_in = m_dot * (h4 - h3)
    Q_out = m_dot * (h6 - h1)

    # CYCLE PERFORMANCE

    w_net = w_t - w_c
    W_net = W_t - W_c

    if Q_in <= 0 or W_t <= 0:
        raise ValueError("Invalid power cycle conditions.")

    eta_th = W_net / Q_in
    BWR = W_c / W_t
    rp = P2 / P1

    energy_error = Q_in - Q_out - W_net

    # RETURN RESULTS

    return {
        "fluid": fluid,
        "mass_flow": m_dot,
        "pressure_ratio": rp,

        "compressor_power": W_c / 1e6,
        "turbine_power": W_t / 1e6,
        "net_power": W_net / 1e6,

        "compressor_work": w_c / 1000,
        "turbine_work": w_t / 1000,
        "net_work": w_net / 1000,

        "heat_input": Q_in / 1e6,
        "heat_rejection": Q_out / 1e6,
        "heat_recovered": Q_recup / 1e6,

        "efficiency": eta_th * 100,
        "back_work_ratio": BWR * 100,
        "DT_min": DT_min,
                "hot_profile": T_hot_profile,
        "cold_profile": T_cold_profile,
        "heat_fraction": heat_fraction,
        "DT_profile": DT_values,
        "pinch_location": pinch_location,
        "pinch_hot": pinch_hot,
        "pinch_cold": pinch_cold,
        "effectiveness": epsilon * 100,
        "DT_required": DT_required,
        "recuperator_valid": (
            q_recup == 0 or DT_min >= DT_required
        ),

        "energy_error": energy_error,

        "temperatures": [
            T1-273.15, T2-273.15, T3-273.15,
            T4-273.15, T5-273.15, T6-273.15
        ],

        "pressures": [
            P1/1e6, P2/1e6, P3/1e6,
            P4/1e6, P5/1e6, P6/1e6
        ],

        "enthalpies": [
            h1/1000, h2/1000, h3/1000,
            h4/1000, h5/1000, h6/1000
        ],

        "entropies": [
            s1/1000, s2/1000, s3/1000,
            s4/1000, s5/1000, s6/1000
        ]
    }