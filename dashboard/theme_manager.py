"""
theme_manager.py — Editorial Environmental Intelligence Design System
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082 | Student: Prince Kumar (Roll 10, Sec K3P25IL)
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
#  Design Tokens (Refined Forest-Green & Slate Editorial Palette)
#  Primary Canvas / Background: #F8FAFC
#  Cards & Panels:              #FFFFFF
#  Primary Brand & Accent:      #14532D, #166534
#  Active Tint Fill:            #ECFDF5
#  Secondary Warm & Accent:     #B45309, #0F766E
#  Primary Text:                #0F172A
#  Secondary Text:              #475569
#  Borders:                     #E2E8F0
#  Status: Good #15803D | Warning #B45309 | Danger #B91C1C
# ─────────────────────────────────────────────────────────────────────────────
LIGHT_TOKENS = {
    "--bg-base":         "#F8FAFC",
    "--bg-surface":      "#FFFFFF",
    "--bg-elevated":     "#FFFFFF",
    "--bg-overlay":      "#F1F5F9",
    "--border":          "#E2E8F0",
    "--border-hover":    "#CBD5E1",
    "--text-primary":    "#0F172A",
    "--text-secondary":  "#475569",
    "--text-muted":      "#64748B",
    "--accent-forest":   "#14532D",
    "--accent-emerald":  "#166534",
    "--accent-teal":     "#0F766E",
    "--accent-amber":    "#B45309",
    "--accent-orange":   "#B45309",
    "--accent-danger":   "#B91C1C",
    "--accent-red":      "#B91C1C",
    "--accent-green":    "#166534",
    "--accent-purple":   "#7C3AED",
    "--accent-blue":     "#166534",  # Forest emerald token alias
    "--primary":         "#166534",
    "--secondary":       "#0F766E",
    "--accent-tint":     "#ECFDF5",
    "--accent-tint-brd": "#A7F3D0",
    "--gradient-hero":   "linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 70%, #F0FDF4 100%)",
    "--gradient-card":   "#FFFFFF",
    "--shadow-card":     "0 1px 3px rgba(15, 23, 42, 0.04), 0 1px 2px rgba(15, 23, 42, 0.02)",
    "--plotly-bg":       "#FFFFFF",
    "--plotly-paper":    "#FFFFFF",
    "--plotly-text":     "#0F172A",
    "--plotly-grid":     "#F1F5F9",
}

DARK_TOKENS = LIGHT_TOKENS  # Pure high-contrast editorial light system

AQI_COLORS = {
    "Good":                    "#15803D",
    "Moderate":                "#B45309",
    "Unhealthy for Sensitive": "#C2410C",
    "Unhealthy":               "#B91C1C",
    "Very Poor":               "#7F1D1D",
    "Hazardous":               "#450A0A",
}


def get_tokens(theme: str = "Light") -> dict:
    """Returns design tokens for the editorial system."""
    return LIGHT_TOKENS


def inject_css(theme: str = "Light"):
    """Injects high-craft, typography-first editorial styling with zero blue elements."""
    t = get_tokens(theme)
    vars_css = "\n".join(f"    {k}: {v};" for k, v in t.items())

    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {{
{vars_css}
}}

html, body, [data-testid="stAppViewContainer"] {{
    background: #F8FAFC !important;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    color: #0F172A !important;
}}

[data-testid="stMain"] {{
    background: #F8FAFC !important;
}}

[data-testid="block-container"] {{
    padding: 1.4rem 2.4rem 2.8rem !important;
    max-width: 1440px !important;
}}

[data-testid="stSidebar"] {{
    background: #FFFFFF !important;
    border-right: 1px solid #E2E8F0 !important;
    box-shadow: 1px 0 3px rgba(15, 23, 42, 0.02) !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    padding-top: 0 !important;
}}

#MainMenu, footer, [data-testid="stHeader"] {{ display:none !important; }}
[data-testid="stDecoration"] {{ display:none !important; }}

h1 {{
    font-size: 1.8rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.025em !important;
    color: #0F172A !important;
    line-height: 1.25 !important;
}}
h2 {{
    font-size: 1.3rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.015em !important;
    color: #0F172A !important;
}}
h3 {{
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    color: #0F172A !important;
}}
p, li {{
    color: #475569 !important;
    line-height: 1.6 !important;
    font-size: 0.88rem !important;
}}

/* Clean Metric Cards with Tabular Numerals */
[data-testid="stMetric"] {{
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 1rem 1.2rem !important;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03) !important;
}}
[data-testid="stMetricLabel"] {{
    font-size: 0.68rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    color: #475569 !important;
}}
[data-testid="stMetricValue"] {{
    font-size: 1.75rem !important;
    font-weight: 800 !important;
    color: #0F172A !important;
    font-variant-numeric: tabular-nums !important;
}}
[data-testid="stMetricDelta"] {{
    font-size: 0.78rem !important;
    font-weight: 600 !important;
}}

/* Primary & Action Buttons (Emerald/Forest) */
.stButton > button {{
    background: #166534 !important;
    color: #FFFFFF !important;
    border: 1px solid #14532D !important;
    border-radius: 8px !important;
    padding: 0.5rem 1.2rem !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    cursor: pointer !important;
    transition: all 0.15s ease !important;
    box-shadow: 0 1px 2px rgba(20, 83, 45, 0.15) !important;
}}
.stButton > button:hover {{
    background: #14532D !important;
    border-color: #052e16 !important;
}}

/* Secondary / Navigation Buttons (High-Contrast Sidebar List) */
[data-testid="stSidebar"] .stButton > button {{
    background: #FFFFFF !important;
    color: #334155 !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 8px !important;
    padding: 0.45rem 0.85rem !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    text-align: left !important;
    box-shadow: none !important;
    justify-content: flex-start !important;
    margin-bottom: 2px !important;
    transition: all 0.12s ease !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
    background: #F1F5F9 !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: #ECFDF5 !important;
    color: #14532D !important;
    border: 1px solid #A7F3D0 !important;
    border-left: 4px solid #166534 !important;
    font-weight: 700 !important;
}}

/* Tabs (Forest Green Active Indicator) */
[data-testid="stTabs"] [role="tablist"] {{
    background: #FFFFFF !important;
    border-radius: 8px !important;
    padding: 4px !important;
    border: 1px solid #E2E8F0 !important;
    gap: 4px !important;
}}
[data-testid="stTabs"] [role="tab"] {{
    border-radius: 6px !important;
    padding: 0.4rem 1rem !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: #475569 !important;
    border: none !important;
}}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background: #166534 !important;
    color: #FFFFFF !important;
}}

/* Inputs & Form Elements */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {{
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 8px !important;
    color: #0F172A !important;
    font-size: 0.86rem !important;
    box-shadow: none !important;
}}
[data-testid="stSelectbox"] > div > div:hover,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextInput"] input:focus {{
    border-color: #166534 !important;
    box-shadow: 0 0 0 2px rgba(22, 101, 52, 0.15) !important;
}}

/* DataFrames */
[data-testid="stDataFrame"] {{
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    background: #FFFFFF !important;
    box-shadow: none !important;
    overflow: hidden !important;
}}

/* Section Headers */
.section-header {{
    display: flex; align-items: center; gap: 9px;
    margin: 1.5rem 0 0.85rem;
    padding-bottom: 0.45rem;
    border-bottom: 1px solid #E2E8F0;
}}
.section-header .sh-icon {{
    width: 28px; height: 28px; border-radius: 6px;
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px;
}}
.section-header .sh-title {{
    font-size: 0.98rem; font-weight: 700;
    color: #0F172A; letter-spacing: -0.01em;
}}
.section-header .sh-sub {{
    font-size: 0.74rem; color: #475569; font-weight: 400;
}}

/* Stat Cards */
.stat-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 1rem 0.9rem;
    text-align: center;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
    margin-bottom: 0.4rem;
}}
.stat-card .sc-val {{
    font-size: 1.7rem; font-weight: 800; color: #0F172A;
    line-height: 1.15; margin: 0.2rem 0;
    font-variant-numeric: tabular-nums;
}}
.stat-card .sc-label {{
    font-size: 0.66rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.06em; color: #475569;
}}
.stat-card .sc-delta {{
    font-size: 0.72rem; font-weight: 500; color: #64748B;
    margin-top: 2px;
}}

/* Editorial Hero Banner */
.hero-banner {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #166534;
    border-radius: 12px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.02);
}}

.notification-bar {{
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-radius: 8px;
    padding: 0.55rem 1rem;
    font-size: 0.8rem;
    color: #14532D;
    display: flex; align-items: center; gap: 8px;
    margin-bottom: 1.1rem;
}}

.pulse-dot {{
    width: 7px; height: 7px; border-radius: 50%;
    background: #15803D;
    display: inline-block;
}}

/* Feature Cards & Badges */
.feature-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0.6rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.02);
}}
.feature-icon {{
    width: 36px;
    height: 36px;
    border-radius: 8px;
    background: #ECFDF5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    flex-shrink: 0;
}}
.progress-bar-wrap {{
    background: #F1F5F9;
    border-radius: 999px;
    height: 6px;
    overflow: hidden;
    width: 100%;
}}
.progress-bar-fill {{
    background: #166534;
    height: 100%;
    border-radius: 999px;
    transition: width 0.3s ease;
}}
.info-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    margin-bottom: 0.8rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.02);
}}
.metric-pill {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
}}
.pill-green, .pill-blue {{
    background: #ECFDF5;
    color: #166534;
    border: 1px solid #A7F3D0;
}}
.pill-amber {{
    background: #FEF3C7;
    color: #B45309;
    border: 1px solid #FDE68A;
}}
.pill-red {{
    background: #FEE2E2;
    color: #B91C1C;
    border: 1px solid #FECACA;
}}

::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: #F8FAFC; }}
::-webkit-scrollbar-thumb {{ background: #CBD5E1; border-radius: 3px; }}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def plotly_theme(theme: str = "Light") -> dict:
    """Returns Plotly layout dictionary styled with the Forest-Green & Slate palette."""
    return dict(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#0F172A",
        font_family="'Plus Jakarta Sans', -apple-system, sans-serif",
        colorway=["#166534", "#0F766E", "#B45309", "#B91C1C", "#15803D", "#475569"],
        xaxis=dict(
            gridcolor="#F1F5F9",
            zerolinecolor="#F1F5F9",
            showgrid=True,
            linecolor="#E2E8F0",
            tickfont=dict(size=11, color="#475569"),
        ),
        yaxis=dict(
            gridcolor="#F1F5F9",
            zerolinecolor="#F1F5F9",
            showgrid=True,
            linecolor="#E2E8F0",
            tickfont=dict(size=11, color="#475569"),
        ),
        margin=dict(l=45, r=20, t=40, b=45),
    )


def apply_plotly_theme(fig, theme: str = "Light"):
    """Applies clean template='plotly_white' and the Forest-Green/Slate palette."""
    t = plotly_theme(theme)
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=t["paper_bgcolor"],
        plot_bgcolor=t["plot_bgcolor"],
        font=dict(family=t["font_family"], color=t["font_color"]),
        xaxis=t["xaxis"],
        yaxis=t["yaxis"],
        margin=t["margin"],
        colorway=t["colorway"],
    )
    return fig


def add_polyfit_trendline(fig, x_data, y_data, color="#14532D", name="OLS Trendline"):
    """
    Safely computes and overlays a linear regression line using numpy.polyfit.
    Guards against missing data, NaNs, non-numerics, and zero-variance inputs without statsmodels.
    """
    try:
        x_clean = np.asarray(pd.to_numeric(x_data, errors="coerce"), dtype=float)
        y_clean = np.asarray(pd.to_numeric(y_data, errors="coerce"), dtype=float)
        mask = np.isfinite(x_clean) & np.isfinite(y_clean)
        x_sub, y_sub = x_clean[mask], y_clean[mask]

        if len(x_sub) > 1 and np.var(x_sub) > 1e-6:
            slope, intercept = np.polyfit(x_sub, y_sub, 1)
            x_line = np.linspace(x_sub.min(), x_sub.max(), 60)
            y_line = slope * x_line + intercept
            fig.add_trace(go.Scatter(
                x=x_line,
                y=y_line,
                mode="lines",
                line=dict(color=color, width=2.2, dash="dash"),
                name=name,
                hoverinfo="skip"
            ))
    except Exception:
        pass


def gauge_chart(value: float, title: str, min_val: float, max_val: float, theme: str = "Light",
                thresholds: list = None) -> go.Figure:
    """Creates a high-contrast radial gauge indicator using the forest green palette."""
    if thresholds is None:
        thresholds = [
            (0,   50,  "#15803D"),
            (50,  100, "#65A30D"),
            (100, 150, "#B45309"),
            (150, 200, "#C2410C"),
            (200, 300, "#B91C1C"),
            (300, 500, "#7F1D1D"),
        ]
    steps = [dict(range=[lo, hi], color=col) for lo, hi, col in thresholds]
    active_col = "#166534"
    for lo, hi, col in thresholds:
        if lo <= value <= hi:
            active_col = col

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(size=12, color="#475569")),
        number=dict(font=dict(size=34, color="#0F172A")),
        gauge=dict(
            axis=dict(range=[min_val, max_val], tickwidth=1, tickcolor="#64748B",
                      tickfont=dict(size=10, color="#64748B")),
            bar=dict(color=active_col, thickness=0.25),
            bgcolor="#F8FAFC",
            borderwidth=1,
            bordercolor="#E2E8F0",
            steps=steps,
            threshold=dict(line=dict(color=active_col, width=3), thickness=0.75, value=value),
        ),
    ))
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#0F172A"),
        height=240,
        margin=dict(l=20, r=20, t=45, b=20),
    )
    return fig


def radar_chart(categories: list, values: list, title: str, theme: str = "Light") -> go.Figure:
    """Creates a polar radar chart using the emerald & slate palette."""
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(22, 101, 52, 0.12)",
        line=dict(color="#166534", width=2.2),
        marker=dict(size=6, color="#166534"),
    ))
    fig.update_layout(
        template="plotly_white",
        polar=dict(
            bgcolor="#F8FAFC",
            radialaxis=dict(visible=True, range=[0, 1], gridcolor="#E2E8F0", tickfont=dict(size=9, color="#64748B")),
            angularaxis=dict(gridcolor="#E2E8F0", tickfont=dict(size=11, color="#475569")),
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans", color="#0F172A"),
        title=dict(text=title, font=dict(size=13, color="#0F172A")),
        height=270,
        margin=dict(l=30, r=30, t=45, b=30),
        showlegend=False,
    )
    return fig


def section_header(icon: str, title: str, subtitle: str = ""):
    """Renders an editorial section header."""
    sub = f'<div class="sh-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(f"""
    <div class="section-header">
        <div class="sh-icon">{icon}</div>
        <div>
            <div class="sh-title">{title}</div>
            {sub}
        </div>
    </div>""", unsafe_allow_html=True)


def aqi_category_color(aqi: float):
    """Categorizes AQI with the green, amber, red scale."""
    if aqi <= 50:   return "Good",                    "#15803D"
    if aqi <= 100:  return "Moderate",                "#65A30D"
    if aqi <= 150:  return "Unhealthy for Sensitive", "#B45309"
    if aqi <= 200:  return "Unhealthy",               "#C2410C"
    if aqi <= 300:  return "Very Poor",               "#B91C1C"
    return "Hazardous", "#7F1D1D"


def aqi_badge_html(aqi: float) -> str:
    cat, col = aqi_category_color(aqi)
    return (f'<span style="display:inline-flex;align-items:center;gap:6px;padding:3px 10px;'
            f'border-radius:999px;font-size:0.76rem;font-weight:700;background:{col}14;'
            f'border:1px solid {col}44;color:{col};">&#9679; {cat}</span>')


def hex_to_rgba(hex_code: str, alpha: float = 0.2) -> str:
    clean_hex = str(hex_code).lstrip("#")
    if len(clean_hex) >= 6:
        r = int(clean_hex[0:2], 16)
        g = int(clean_hex[2:4], 16)
        b = int(clean_hex[4:6], 16)
        return f"rgba({r}, {g}, {b}, {alpha})"
    return str(hex_code)
