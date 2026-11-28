"""
theme_manager.py — Premium Enterprise Design System
Weather-Aware Air-Pollution Exposure Equity Analysis System
SIH 2026 | Problem ID: SIH26082
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# ─────────────────────────────────────────────────────────────────────────────
#  Design Tokens (Official Palette Specification)
#  Background:     #F4F7FB
#  Main Cards:     #FFFFFF
#  Primary:        #2563EB
#  Secondary:      #60A5FA
#  Main Text:      #172B4D
#  Secondary Text: #64748B
#  Borders:        #E2E8F0
#  Success:        #16A34A
#  Warning:        #F59E0B
#  Danger:         #DC2626
#  Accent:         #7C3AED
# ─────────────────────────────────────────────────────────────────────────────
LIGHT_TOKENS = {
    "--bg-base":         "#F4F7FB",
    "--bg-surface":      "#FFFFFF",
    "--bg-elevated":     "#FFFFFF",
    "--bg-overlay":      "#F8FAFC",
    "--border":          "#E2E8F0",
    "--border-hover":    "#60A5FA",
    "--text-primary":    "#172B4D",
    "--text-secondary":  "#64748B",
    "--text-muted":      "#94A3B8",
    "--accent-blue":     "#2563EB",
    "--accent-cyan":     "#0EA5E9",
    "--accent-purple":   "#7C3AED",
    "--accent-green":    "#16A34A",
    "--accent-orange":   "#F59E0B",
    "--accent-red":      "#DC2626",
    "--gradient-hero":   "linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 60%, #EFF6FF 100%)",
    "--gradient-card":   "#FFFFFF",
    "--gradient-accent": "linear-gradient(135deg, #2563EB 0%, #3B82F6 100%)",
    "--shadow-card":     "0 2px 10px rgba(23, 43, 77, 0.05), 0 1px 3px rgba(23, 43, 77, 0.03)",
    "--shadow-glow":     "0 4px 18px rgba(37, 99, 235, 0.15)",
    "--plotly-bg":       "#FFFFFF",
    "--plotly-paper":    "#FFFFFF",
    "--plotly-text":     "#172B4D",
    "--plotly-grid":     "#F1F5F9",
}

# Supported fallback Dark Tokens
DARK_TOKENS = {
    "--bg-base":         "#0F172A",
    "--bg-surface":      "#1E293B",
    "--bg-elevated":     "#1E293B",
    "--bg-overlay":      "#334155",
    "--border":          "#334155",
    "--border-hover":    "#60A5FA",
    "--text-primary":    "#F8FAFC",
    "--text-secondary":  "#94A3B8",
    "--text-muted":      "#64748B",
    "--accent-blue":     "#3B82F6",
    "--accent-cyan":     "#38BDF8",
    "--accent-purple":   "#A855F7",
    "--accent-green":    "#22C55E",
    "--accent-orange":   "#F59E0B",
    "--accent-red":      "#EF4444",
    "--gradient-hero":   "linear-gradient(135deg, #1E293B 0%, #0F172A 100%)",
    "--gradient-card":   "#1E293B",
    "--gradient-accent": "linear-gradient(135deg, #2563EB 0%, #3B82F6 100%)",
    "--shadow-card":     "0 4px 20px rgba(0, 0, 0, 0.25)",
    "--shadow-glow":     "0 0 20px rgba(59, 130, 246, 0.25)",
    "--plotly-bg":       "#1E293B",
    "--plotly-paper":    "#1E293B",
    "--plotly-text":     "#F8FAFC",
    "--plotly-grid":     "#334155",
}

AQI_COLORS = {
    "Good":                    "#16A34A",
    "Moderate":                "#F59E0B",
    "Unhealthy for Sensitive": "#F97316",
    "Unhealthy":               "#EF4444",
    "Very Poor":               "#7C3AED",
    "Hazardous":               "#7F1D1D",
}


def get_tokens(theme: str = "Light") -> dict:
    """Returns the design tokens for the requested theme (defaults to Light)."""
    return DARK_TOKENS if theme == "Dark" else LIGHT_TOKENS


def inject_css(theme: str = "Light"):
    """Injects high-end, responsive light-mode CSS styling for all Streamlit elements."""
    t = get_tokens(theme)
    vars_css = "\n".join(f"    {k}: {v};" for k, v in t.items())

    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

:root {{
{vars_css}
}}

html, body, [data-testid="stAppViewContainer"] {{
    background: var(--bg-base) !important;
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif !important;
    color: var(--text-primary) !important;
}}

[data-testid="stMain"] {{
    background: var(--bg-base) !important;
}}

[data-testid="block-container"] {{
    padding: 1.2rem 2.2rem 2.5rem !important;
    max-width: 1440px !important;
}}

[data-testid="stSidebar"] {{
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 2px 0 12px rgba(23, 43, 77, 0.04) !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    padding-top: 0 !important;
}}

#MainMenu, footer, [data-testid="stHeader"] {{ display:none !important; }}
[data-testid="stDecoration"] {{ display:none !important; }}

h1 {{
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.025em !important;
    color: var(--text-primary) !important;
    line-height: 1.2 !important;
}}
h2 {{
    font-size: 1.35rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.015em !important;
    color: var(--text-primary) !important;
}}
h3 {{
    font-size: 1.1rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
}}
p, li {{
    color: var(--text-secondary) !important;
    line-height: 1.6 !important;
    font-size: 0.9rem !important;
}}

/* Metric Cards */
[data-testid="stMetric"] {{
    background: var(--bg-surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 1.1rem 1.3rem !important;
    box-shadow: var(--shadow-card) !important;
    transition: all 0.2s ease !important;
}}
[data-testid="stMetric"]:hover {{
    border-color: var(--border-hover) !important;
    box-shadow: var(--shadow-glow) !important;
    transform: translateY(-2px) !important;
}}
[data-testid="stMetricLabel"] {{
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
    color: var(--text-muted) !important;
}}
[data-testid="stMetricValue"] {{
    font-size: 1.8rem !important;
    font-weight: 800 !important;
    color: var(--text-primary) !important;
}}
[data-testid="stMetricDelta"] {{
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}}

/* Buttons */
.stButton > button {{
    background: var(--gradient-accent) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.3rem !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25) !important;
}}
.stButton > button:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35) !important;
    filter: brightness(1.05) !important;
}}

/* Tabs */
[data-testid="stTabs"] [role="tablist"] {{
    background: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 5px !important;
    border: 1px solid var(--border) !important;
    gap: 4px !important;
    box-shadow: var(--shadow-card) !important;
}}
[data-testid="stTabs"] [role="tab"] {{
    border-radius: 8px !important;
    padding: 0.45rem 1.1rem !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    color: var(--text-secondary) !important;
    transition: all 0.2s ease !important;
    border: none !important;
}}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background: var(--accent-blue) !important;
    color: #FFFFFF !important;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.3) !important;
}}

/* Inputs & Form Controls */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {{
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
    font-size: 0.88rem !important;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}}
[data-testid="stSelectbox"] > div > div:hover,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextInput"] input:focus {{
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}}

/* DataFrames */
[data-testid="stDataFrame"] {{
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    background: #FFFFFF !important;
    box-shadow: var(--shadow-card) !important;
    overflow: hidden !important;
}}

/* Expanders */
[data-testid="stExpander"] {{
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    box-shadow: var(--shadow-card) !important;
    overflow: hidden !important;
}}
[data-testid="stExpander"] summary {{
    font-weight: 600 !important;
    color: var(--text-primary) !important;
}}

/* Custom Component Classes */
.section-header {{
    display: flex; align-items: center; gap: 10px;
    margin: 1.6rem 0 0.9rem;
    padding-bottom: 0.5rem;
    border-bottom: 1.5px solid var(--border);
}}
.section-header .sh-icon {{
    width: 32px; height: 32px; border-radius: 8px;
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px;
}}
.section-header .sh-title {{
    font-size: 1rem; font-weight: 700;
    color: var(--text-primary); letter-spacing: -0.01em;
}}
.section-header .sh-sub {{
    font-size: 0.75rem; color: var(--text-secondary); font-weight: 400;
}}

.stat-card {{
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.1rem 1rem;
    text-align: center;
    box-shadow: var(--shadow-card);
    transition: all 0.2s ease;
    margin-bottom: 0.5rem;
}}
.stat-card:hover {{
    border-color: var(--border-hover);
    box-shadow: var(--shadow-glow);
    transform: translateY(-2px);
}}
.stat-card .sc-val {{
    font-size: 1.85rem; font-weight: 800; color: var(--text-primary);
    line-height: 1.15; margin: 0.25rem 0;
}}
.stat-card .sc-label {{
    font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.08em; color: var(--text-secondary);
}}
.stat-card .sc-delta {{
    font-size: 0.72rem; font-weight: 500; color: var(--text-muted);
    margin-top: 3px;
}}

.hero-banner {{
    background: var(--gradient-hero);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 2.2rem 2.4rem;
    margin-bottom: 1.4rem;
    box-shadow: var(--shadow-card);
    position: relative; overflow: hidden;
}}

.notification-bar {{
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    border-radius: 10px;
    padding: 0.65rem 1.2rem;
    font-size: 0.82rem;
    color: #1E40AF;
    display: flex; align-items: center; gap: 8px;
    margin-bottom: 1.2rem;
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.05);
}}

.info-card {{
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.3rem;
    box-shadow: var(--shadow-card);
    transition: all 0.2s ease;
    margin-bottom: 0.8rem;
}}
.info-card:hover {{
    border-color: var(--border-hover);
    box-shadow: var(--shadow-glow);
    transform: translateY(-2px);
}}

.feature-card {{
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem;
    display: flex; gap: 12px; align-items: flex-start;
    box-shadow: var(--shadow-card);
    transition: all 0.2s ease;
    margin-bottom: 0.6rem;
}}
.feature-card:hover {{
    border-color: var(--border-hover);
    box-shadow: var(--shadow-glow);
}}
.feature-icon {{
    width: 38px; height: 38px; border-radius: 10px;
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px; flex-shrink: 0;
}}

.aqi-badge {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 12px; border-radius: 999px;
    font-size: 0.78rem; font-weight: 700;
    letter-spacing: 0.02em;
}}

@keyframes pulse {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50%       {{ opacity: 0.5; transform: scale(1.25); }}
}}
.pulse-dot {{
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--accent-green);
    animation: pulse 2s infinite;
    display: inline-block;
}}

::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: #F1F5F9; }}
::-webkit-scrollbar-thumb {{ background: #CBD5E1; border-radius: 3px; }}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def plotly_theme(theme: str = "Light") -> dict:
    """Returns Plotly layout dictionary styled for the crisp Light theme."""
    t = get_tokens(theme)
    return dict(
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor=t["--plotly-bg"],
        font_color=t["--plotly-text"],
        font_family="'Plus Jakarta Sans', 'Inter', sans-serif",
        colorway=["#2563EB", "#60A5FA", "#16A34A", "#F59E0B", "#EF4444", "#7C3AED", "#0EA5E9"],
        xaxis=dict(
            gridcolor=t["--plotly-grid"],
            zerolinecolor=t["--plotly-grid"],
            showgrid=True,
            linecolor=t["--border"],
            tickfont=dict(size=11, color=t["--text-secondary"]),
        ),
        yaxis=dict(
            gridcolor=t["--plotly-grid"],
            zerolinecolor=t["--plotly-grid"],
            showgrid=True,
            linecolor=t["--border"],
            tickfont=dict(size=11, color=t["--text-secondary"]),
        ),
        margin=dict(l=50, r=20, t=50, b=50),
    )


def apply_plotly_theme(fig, theme: str = "Light"):
    """Applies the cohesive light-theme styling to any Plotly figure."""
    t = plotly_theme(theme)
    fig.update_layout(
        paper_bgcolor=t["paper_bgcolor"],
        plot_bgcolor=t["plot_bgcolor"],
        font=dict(family=t["font_family"], color=t["font_color"]),
        xaxis=t["xaxis"],
        yaxis=t["yaxis"],
        margin=t["margin"],
        colorway=t["colorway"],
    )
    return fig


def gauge_chart(value: float, title: str, min_val: float, max_val: float, theme: str = "Light",
                thresholds: list = None) -> go.Figure:
    """Creates a high-contrast radial gauge indicator on a pure white surface."""
    t = get_tokens(theme)
    if thresholds is None:
        thresholds = [
            (0,   50,  "#16A34A"),
            (50,  100, "#F59E0B"),
            (100, 150, "#F97316"),
            (150, 200, "#EF4444"),
            (200, 300, "#7C3AED"),
            (300, 500, "#7F1D1D"),
        ]
    steps = [dict(range=[lo, hi], color=col) for lo, hi, col in thresholds]
    active_col = "#EF4444"
    for lo, hi, col in thresholds:
        if lo <= value <= hi:
            active_col = col

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(size=13, color=t["--text-secondary"], family="Plus Jakarta Sans")),
        number=dict(font=dict(size=36, color=t["--text-primary"], family="Plus Jakarta Sans")),
        gauge=dict(
            axis=dict(range=[min_val, max_val], tickwidth=1,
                      tickcolor=t["--text-muted"],
                      tickfont=dict(size=10, color=t["--text-muted"])),
            bar=dict(color=active_col, thickness=0.25),
            bgcolor="#F8FAFC",
            borderwidth=1,
            bordercolor=t["--border"],
            steps=steps,
            threshold=dict(line=dict(color=active_col, width=3), thickness=0.75, value=value),
        ),
    ))
    fig.update_layout(
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor=t["--plotly-bg"],
        font=dict(family="Plus Jakarta Sans, sans-serif", color=t["--text-primary"]),
        height=260,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def radar_chart(categories: list, values: list, title: str, theme: str = "Light") -> go.Figure:
    """Creates an elegant polar radar chart for environmental indicators."""
    t = get_tokens(theme)
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(37, 99, 235, 0.12)",
        line=dict(color=t["--accent-blue"], width=2.5),
        marker=dict(size=7, color=t["--accent-blue"]),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#F8FAFC",
            radialaxis=dict(visible=True, range=[0, 1],
                            gridcolor=t["--border"], tickfont=dict(size=9, color=t["--text-muted"])),
            angularaxis=dict(gridcolor=t["--border"],
                             tickfont=dict(size=11, color=t["--text-secondary"])),
        ),
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor=t["--plotly-bg"],
        font=dict(family="Plus Jakarta Sans", color=t["--text-primary"]),
        title=dict(text=title, font=dict(size=13, color=t["--text-primary"])),
        height=280,
        margin=dict(l=30, r=30, t=50, b=30),
        showlegend=False,
    )
    return fig


def section_header(icon: str, title: str, subtitle: str = ""):
    """Renders a section header with clean typography and soft icon container."""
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
    """Categorizes numerical AQI into standard color codes."""
    if aqi <= 50:   return "Good",                    "#16A34A"
    if aqi <= 100:  return "Moderate",                "#F59E0B"
    if aqi <= 150:  return "Unhealthy for Sensitive", "#F97316"
    if aqi <= 200:  return "Unhealthy",               "#EF4444"
    if aqi <= 300:  return "Very Poor",               "#7C3AED"
    return "Hazardous", "#7F1D1D"


def aqi_badge_html(aqi: float) -> str:
    """Generates an HTML badge for AQI category."""
    cat, col = aqi_category_color(aqi)
    return (f'<span class="aqi-badge" style="background:{col}14;'
            f'border:1.5px solid {col}55;color:{col};">'
            f'&#9679; {cat}</span>')


def hex_to_rgba(hex_code: str, alpha: float = 0.2) -> str:
    """Converts hex color code to rgba."""
    clean_hex = str(hex_code).lstrip("#")
    if len(clean_hex) >= 6:
        r = int(clean_hex[0:2], 16)
        g = int(clean_hex[2:4], 16)
        b = int(clean_hex[4:6], 16)
        return f"rgba({r}, {g}, {b}, {alpha})"
    return str(hex_code)
