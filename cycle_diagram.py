import streamlit as st
import xml.etree.ElementTree as ET

def temperature_color(temp):

    # Temperature and RGB color scale
    colors = [
        (35,  (0, 140, 255)),
        (100, (0, 220, 255)),
        (250, (0, 220, 120)),
        (400, (255, 220, 0)),
        (550, (255, 125, 0)),
        (700, (255, 45, 45))
    ]

    if temp <= colors[0][0]:
        return "#008CFF"

    if temp >= colors[-1][0]:
        return "#FF2D2D"

    # Linear interpolation between colors
    for i in range(len(colors) - 1):

        T_low, C_low = colors[i]
        T_high, C_high = colors[i + 1]

        if T_low <= temp <= T_high:

            ratio = (temp - T_low) / (T_high - T_low)

            R = int(C_low[0] + ratio * (C_high[0] - C_low[0]))
            G = int(C_low[1] + ratio * (C_high[1] - C_low[1]))
            B = int(C_low[2] + ratio * (C_high[2] - C_low[2]))

            return f"#{R:02X}{G:02X}{B:02X}"

        
def draw_cycle(results):

    # Extract thermodynamic properties
    T = results["temperatures"]
    P = results["pressures"]

        # Dynamic pipe colors
    C1 = temperature_color(T[0])
    C2 = temperature_color(T[1])
    C3 = temperature_color(T[2])
    C4 = temperature_color(T[3])
    C5 = temperature_color(T[4])
    C6 = temperature_color(T[5])

    # Fluid animation speed
    m_dot = results["mass_flow"]
    speed = max(0.3, min(4.0, 74.213 / m_dot))

    # Shaft animation speed
    shaft_speed = 0.6

        # Heat transfer rates in MW
    Q_in = results["heat_input"]
    Q_out = results["heat_rejection"]
    Q_recup = results["heat_recovered"]

    # Heat transfer animation periods
    heater_speed = max(0.3, min(4.0, 25 / max(Q_in, 0.01)))

    cooler_speed = max(0.3, min(4.0, 25 / max(Q_out, 0.01)))

    recup_speed = max(0.3, min(4.0, 25 / max(Q_recup, 0.01)))

    # Hide inactive heat transfer animations
    heater_visible = 1 if Q_in > 0 else 0
    cooler_visible = 1 if Q_out > 0 else 0
    recup_visible = 1 if Q_recup > 0 else 0

    # Define engineering schematic
    svg = f"""

    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 1100 900">

    <!-- Background -->

    <rect width="1100" height="900"
          fill="#101820" rx="18"/>

    <!-- Arrow definitions -->

    <defs>
        <marker id="arrow"
                markerWidth="5"
                markerHeight="5"
                refX="4"
                refY="2"
                orient="auto">

            <path d="M0,0 L4,2 L0,4 Z"
                  fill="#E2E8F0"/>

        </marker>
    </defs>

    <!-- CONNECTING PIPES -->

    <g fill="none"
       stroke-width="5"
       stroke-linejoin="round">

        <!-- State 1: Cooler to compressor -->

        <path d="M150 300 V60 H370 V115"
              stroke="{C1}"
              marker-end="url(#arrow)"/>

        <!-- State 2: Compressor to recuperator -->

        <path d="M270 210 V600 H430"
              stroke="{C2}"
               stroke-width="5"/>

        <!-- State 3: Recuperator to heater -->

        <path d="M670 600 H820 V485"
              stroke="{C3}"
              marker-end="url(#arrow)"/>

        <!-- State 4: Heater to turbine -->

        <path d="M820 300 V215"
              stroke="{C4}"
              marker-end="url(#arrow)"/>

        <!-- State 5: Turbine to recuperator -->

        <path d="M720 135 V60 H960 V660 H670"
              stroke="{C5}"
              marker-end="url(#arrow)"/>

        <!-- State 6: Recuperator to cooler -->

        <path d="M430 660 H150 V480"
              stroke="{C6}"
              marker-end="url(#arrow)"/>

    </g>
    <!-- ANIMATED FLUID FLOW -->

<g fill="none"
   stroke="#FFFFFF"
   stroke-width="3"
   stroke-linecap="round"
   stroke-dasharray="8 32"
   opacity="0.9">

    <!-- State 1 -->

    <path d="M150 300 V60 H370 V115">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

    <!-- State 2 -->

    <path d="M270 195 V600 H430">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

    <!-- State 3 -->

    <path d="M670 600 H820 V485">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

    <!-- State 4 -->

    <path d="M820 300 V215">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

    <!-- State 5 -->

    <path d="M720 135 V60 H960 V660 H670">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

    <!-- State 6 -->

    <path d="M430 660 H150 V480">
        <animate attributeName="stroke-dashoffset"
                 from="40" to="0"
                 dur="{speed}s"
                 repeatCount="indefinite"/>
    </path>

</g>

<!-- ANIMATED MECHANICAL SHAFT -->

<defs>

    <!-- Metallic cylindrical appearance -->

    <linearGradient id="shaftGradient"
                    x1="0%" y1="0%"
                    x2="0%" y2="100%">

        <stop offset="0%" stop-color="#334155"/>
        <stop offset="25%" stop-color="#94A3B8"/>
        <stop offset="45%" stop-color="#F1F5F9"/>
        <stop offset="65%" stop-color="#94A3B8"/>
        <stop offset="100%" stop-color="#334155"/>

    </linearGradient>

    <!-- Shaft boundary -->

    <clipPath id="shaftClip">
        <rect x="370" y="153"
              width="350" height="24"
              rx="4"/>
    </clipPath>

    <!-- Rotating surface markings -->

    <pattern id="shaftPattern"
             width="40"
             height="24"
             patternUnits="userSpaceOnUse">

        <path d="M0 4 H40"
              stroke="#475569"
              stroke-width="3"
              opacity="0.7"/>

        <path d="M0 7 H40"
              stroke="#FFFFFF"
              stroke-width="1"
              opacity="0.6"/>

        <animateTransform
            attributeName="patternTransform"
            type="translate"
            from="0 0"
            to="0 24"
            dur="{shaft_speed}s"
            repeatCount="indefinite"/>

    </pattern>

</defs>

<!-- Main shaft body -->

<rect x="370" y="153"
      width="350" height="24"
      fill="url(#shaftGradient)"
      stroke="#64748B"
      stroke-width="1"
      rx="4"/>

<!-- Animated shaft surface -->

<g clip-path="url(#shaftClip)">

    <rect x="370" y="153"
          width="350" height="24"
          fill="url(#shaftPattern)"/>

</g>

<!-- Compressor coupling -->

<rect x="375" y="147"
      rx="4"
      fill="url(#shaftGradient)"
      stroke="#64748B"
      stroke-width="2"/>

<!-- Turbine coupling -->

<rect x="690" y="147"
      width="25" height="36"
      rx="4"
      fill="url(#shaftGradient)"
      stroke="#64748B"
      stroke-width="2"/>

    t="4"
          fill="#CBD5E1"/>
    <!-- COMPRESSOR -->

    <polygon points="270,135 370,115 370,215 270,195"
             fill="#0D9488"
             stroke="#5EEAD4"
             stroke-width="3"/>

    <path d="M270 195 V210"
          stroke="#2DD4BF"
          stroke-width="5"/>

    <!-- TURBINE -->

    <polygon points="720,135 820,115 820,215 720,195"
             fill="#D97706"
             stroke="#FCD34D"
             stroke-width="3"/>

    <!-- COOLER -->

    <rect x="105" y="300"
          width="90" height="180"
          fill="#075985"
          stroke="#38BDF8"
          stroke-width="3"
          rx="8"/>

    <g stroke="#7DD3FC" stroke-width="4">

        <line x1="120" y1="315" x2="120" y2="465"/>
        <line x1="135" y1="315" x2="135" y2="465"/>
        <line x1="150" y1="315" x2="150" y2="465"/>
        <line x1="165" y1="315" x2="165" y2="465"/>
        <line x1="180" y1="315" x2="180" y2="465"/>

    </g>

    <!-- EXTERNAL HEATER -->

    <rect x="775" y="300"
          width="90" height="185"
          fill="#7F1D1D"
          stroke="#FB923C"
          stroke-width="3"
          rx="8"/>

    <polyline
        points="820,315 820,330 790,345
                850,360 790,375 850,390
                790,405 850,420 790,435
                820,450 820,470"
        fill="none"
        stroke="#FDBA74"
        stroke-width="5"/>


        <!-- ANIMATED HEATER HEAT INPUT -->

<g fill="#FF5733" opacity="{heater_visible}">

    <g>
        <path d="M0 0 L15 -12 V-5 H35
         V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="945 335"
            to="870 335"
            dur="{heater_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{heater_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>
        <path d="M0 0 L15 -12 V-5 H35
         V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="945 390"
            to="870 390"
            dur="{heater_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{heater_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>
        <path d="M0 0 L15 -12 V-5 H35
         V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="945 445"
            to="870 445"
            dur="{heater_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{heater_speed}s"
                 repeatCount="indefinite"/>
    </g>

</g>

<!-- ANIMATED COOLER HEAT REJECTION -->

<g fill="#38BDF8" opacity="{cooler_visible}">

    <g>
        <path d="M0 0 L15 -12 V-5 H35
                 V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="65 325"
            to="5 325"
            dur="{cooler_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{cooler_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>
        <path d="M0 0 L15 -12 V-5 H35
                 V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="65 355"
            to="5 355"
            dur="{cooler_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{cooler_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>

        <path d="M0 0 L15 -12 V-5 H35
                 V5 H15 V12 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="65 455"
            to="5 455"
            dur="{cooler_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{cooler_speed}s"
                 repeatCount="indefinite"/>
    </g>

</g>


    <!-- RECUPERATOR -->

    <rect x="430" y="565"
          width="240" height="130"
          fill="#3B3420"
          stroke="#FACC15"
          stroke-width="3"
          rx="8"/>

    <line x1="430" y1="630"
          x2="670" y2="630"
          stroke="#FACC15"
          stroke-width="2"/>

    <!-- Cold side -->

    <polyline
        points="430,600 455,580 485,615
                515,580 545,615 575,580
                605,615 635,580 670,600"
        fill="none"
        stroke="#5EEAD4"
        stroke-width="4"/>

    <!-- Hot side -->

    <polyline
        points="670,660 635,680 605,645
                575,680 545,645 515,680
                485,645 455,680 430,660"
        fill="none"
        stroke="#FB923C"
        stroke-width="4"/>

<!-- INTERNAL RECUPERATOR HEAT TRANSFER -->

<g fill="#FF9933" opacity="{recup_visible}">

    <g>
        <path d="M-4 0 V-10 H-9 L0 -22
                 L9 -10 H4 V0 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="470 650"
            to="470 622"
            dur="{recup_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{recup_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>
        <path d="M-4 0 V-10 H-9 L0 -22
                 L9 -10 H4 V0 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="550 650"
            to="550 622"
            dur="{recup_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{recup_speed}s"
                 repeatCount="indefinite"/>
    </g>

    <g>
        <path d="M-4 0 V-10 H-9 L0 -22
                 L9 -10 H4 V0 Z"/>

        <animateTransform
            attributeName="transform"
            type="translate"
            from="630 650"
            to="630 622"
            dur="{recup_speed}s"
            repeatCount="indefinite"/>

        <animate attributeName="opacity"
                 values="0;1;1;0"
                 dur="{recup_speed}s"
                 repeatCount="indefinite"/>
    </g>

</g>

<!-- LIVE HEAT TRANSFER READINGS -->

<g font-family="Arial"
   font-size="16"
   font-weight="bold"
   text-anchor="middle">

    <!-- Heater -->

    <text x="722" y="420"
          fill="#FF7849">
          {Q_in:.2f} MW
    </text>

    <!-- Cooler -->

    <text x="52" y="420"
          fill="#38BDF8">
          {Q_out:.2f} MW
    </text>

    <!-- Recuperator -->

    <text x="550" y="520"
          fill="#CBD5E1"
          font-size="15">
          HEAT RECOVERED
    </text>

    <text x="550" y="545"
          fill="#FBBF24"
          font-size="20">
          {Q_recup:.3f} MW
    </text>

</g>


    <!-- COMPONENT LABELS -->

<g fill="#F1F5F9"
   font-family="Arial"
   font-size="19"
   font-weight="bold"
   text-anchor="middle">

    <text x="355" y="250">Compressor</text>

    <text x="745" y="250">Turbine</text>

    <text x="52" y="395">Cooler</text>

    <text x="722" y="395">Heater</text>

    <text x="550" y="730">Recuperator</text>

</g>

<!-- COMPONENT POWER READINGS -->

<g font-family="Arial"
   font-size="17"
   text-anchor="middle">

    <text x="355" y="275"
          fill="#2DD4BF">
          {results["compressor_power"]:.3f} MW
    </text>

    <text x="745" y="275"
          fill="#FBBF24">
          {results["turbine_power"]:.3f} MW
    </text>

   <text x="545" y="135"
      fill="#CBD5E1"
      font-size="17"
      font-weight="bold">
      MECHANICAL SHAFT
</text>

</g>

    <!-- LIVE STATE PROPERTIES -->

    <g font-family="Arial"
       font-size="17"
       fill="#E2E8F0">

        <!-- State 1 -->

        <text x="25" y="145"
              fill="{C1}"
              font-weight="bold">STATE 1</text>

        <text x="25" y="170">{T[0]:.2f} °C</text>
        <text x="25" y="195">{P[0]:.2f} MPa</text>

        <!-- State 2 -->

        <text x="295" y="360"
              fill="{C2}"
              font-weight="bold">STATE 2</text>

        <text x="295" y="385">{T[1]:.2f} °C</text>
        <text x="295" y="410">{P[1]:.2f} MPa</text>

        <!-- State 3 -->

        <text x="680" y="520"
              fill="{C3}"
              font-weight="bold">STATE 3</text>

        <text x="680" y="545">{T[2]:.2f} °C</text>
        <text x="680" y="570">{P[2]:.2f} MPa</text>

        <!-- State 4 -->

        <text x="850" y="225"
              fill="{C4}"
              font-weight="bold">STATE 4</text>

        <text x="850" y="250">{T[3]:.2f} °C</text>
        <text x="850" y="275">{P[3]:.2f} MPa</text>

        <!-- State 5 -->

        <text x="975" y="350"
              fill="{C5}"
              font-weight="bold">STATE 5</text>

        <text x="975" y="375">{T[4]:.2f} °C</text>
        <text x="975" y="400">{P[4]:.2f} MPa</text>


        <!-- State 6 -->

<text x="285" y="685"
      fill="{C6}"
      font-weight="bold">STATE 6</text>

<text x="285" y="710">{T[5]:.2f} °C</text>
<text x="285" y="735">{P[5]:.2f} MPa</text>

<!-- WORKING FLUID INFORMATION -->

<g font-family="Arial"
   text-anchor="middle">

    <text x="547" y="215"
          font-size="15"
          fill="#94A3B8">
          WORKING FLUID
    </text>

    <text x="547" y="240"
          font-size="22"
          font-weight="bold"
          fill="#E2E8F0">
          {results["fluid"]}
    </text>

    <text x="547" y="265"
          font-size="17"
          fill="#38BDF8">
          ṁ = {results["mass_flow"]:.3f} kg/s
    </text>

</g>

    <!-- CENTRAL PERFORMANCE DISPLAY -->

    <rect x="425" y="290"
          width="245" height="190"
          fill="#192632"
          stroke="#334155"
          stroke-width="2"
          rx="12"/>

    <g font-family="Arial"
       text-anchor="middle">

        <text x="547" y="325"
              font-size="16"
              fill="#94A3B8">
              NET POWER OUTPUT
        </text>

        <text x="547" y="365"
              font-size="30"
              font-weight="bold"
              fill="#38BDF8">
              {results["net_power"]:.3f} MW
        </text>

        <text x="547" y="410"
              font-size="16"
              fill="#94A3B8">
              THERMAL EFFICIENCY
        </text>

        <text x="547" y="450"
              font-size="30"
              font-weight="bold"
              fill="#34D399">
              {results["efficiency"]:.2f} %
        </text>

    </g>

    </g>
    <!-- TEMPERATURE COLOR LEGEND -->

<defs>

    <linearGradient id="temperatureGradient"
                    x1="0%" y1="0%"
                    x2="100%" y2="0%">

        <stop offset="0%" stop-color="#008CFF"/>

        <stop offset="9.77%" stop-color="#00DCFF"/>

        <stop offset="32.33%" stop-color="#00DC78"/>

        <stop offset="54.89%" stop-color="#FFDC00"/>

        <stop offset="77.44%" stop-color="#FF7D00"/>

        <stop offset="100%" stop-color="#FF2D2D"/>

    </linearGradient>

</defs>

<!-- Separator line -->

<line x1="100" y1="760"
      x2="1000" y2="760"
      stroke="#334155"
      stroke-width="1.5"/>

<!-- Legend title -->

<text x="550" y="790"
      fill="#CBD5E1"
      font-family="Arial"
      font-size="17"
      font-weight="bold"
      text-anchor="middle">
      FLUID TEMPERATURE (°C)
</text>

<!-- Gradient bar -->

<rect x="150" y="810"
      width="800" height="18"
      fill="url(#temperatureGradient)"
      rx="5"/>

<!-- Temperature tick marks -->

<g stroke="#CBD5E1" stroke-width="1.5">

    <line x1="150" y1="830" x2="150" y2="840"/>

    <line x1="228" y1="830" x2="228" y2="840"/>

    <line x1="409" y1="830" x2="409" y2="840"/>

    <line x1="589" y1="830" x2="589" y2="840"/>

    <line x1="770" y1="830" x2="770" y2="840"/>

    <line x1="950" y1="830" x2="950" y2="840"/>

</g>

<!-- Temperature labels -->

<g fill="#E2E8F0"
   font-family="Arial"
   font-size="16"
   text-anchor="middle">

    <text x="150" y="860">≤35</text>

    <text x="228" y="860">100</text>

    <text x="409" y="860">250</text>

    <text x="589" y="860">400</text>

    <text x="770" y="860">550</text>

    <text x="950" y="860">≥700</text>

</g>

    </svg>
    """

  #  st.image(svg.strip(), width="stretch")

    try:
        ET.fromstring(svg.strip())
        st.image(svg.strip(), width="stretch")

    except ET.ParseError as error:
        st.error(f"SVG Error: {error}")

        lines = svg.strip().splitlines()
        line_number = error.position[0]

        st.code(lines[line_number - 1])