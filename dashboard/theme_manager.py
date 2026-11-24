"""
theme_manager.py — Premium SaaS Design System
Weather-Aware Air-Pollution Exposure Equity Analysis System
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# ─────────────────────────────────────────────
#  Design Tokens
# ─────────────────────────────────────────────
DARK_TOKENS = {
    "--bg-base":         "#0a0e1a",
    "--bg-surface":      "#111827",
    "--bg-elevated":     "#1a2235",
    "--bg-overlay":      "#1e2d45",
    "--border":          "rgba(99,120,180,0.18)",
    "--border-hover":    "rgba(99,180,255,0.40)",
    "--text-primary":    "#e8edf8",
    "--text-secondary":  "#8899bb",
    "--text-muted":      "#4a5a7a",
    "--accent-blue":     "#3b82f6",
    "--accent-cyan":     "#06b6d4",
    "--accent-purple":   "#8b5cf6",
    "--accent-green":    "#10b981",
    "--accent-orange":   "#f59e0b",
    "--accent-red":      "#ef4444",
    "--gradient-hero":   "linear-gradient(135deg,#0a0e1a 0%,#111827 50%,#0d1a2e 100%)",
    "--gradient-card":   "linear-gradient(145deg,rgba(26,34,53,0.9),rgba(17,24,39,0.95))",
    "--gradient-accent": "linear-gradient(135deg,#3b82f6,#06b6d4)",
    "--shadow-card":     "0 4px 24px rgba(0,0,0,0.5)",
    "--shadow-glow":     "0 0 20px rgba(59,130,246,0.25)",
    "--plotly-bg":       "#111827",
    "--plotly-paper":    "#111827",
    "--plotly-text":     "#e8edf8",
    "--plotly-grid":     "rgba(99,120,180,0.12)",
}

LIGHT_TOKENS = {
    "--bg-base":         "#f0f4ff",
    "--bg-surface":      "#ffffff",
    "--bg-elevated":     "#f7f9ff",
    "--bg-overlay":      "#eef2fc",
    "--border":          "rgba(100,120,200,0.15)",
    "--border-hover":    "rgba(59,130,246,0.40)",
    "--text-primary":    "#0f1729",
    "--text-secondary":  "#3a4a6a",
    "--text-muted":      "#7a8aaa",
    "--accent-blue":     "#2563eb",
    "--accent-cyan":     "#0891b2",
    "--accent-purple":   "#7c3aed",
    "--accent-green":    "#059669",
    "--accent-orange":   "#d97706",
    "--accent-red":      "#dc2626",
    "--gradient-hero":   "linear-gradient(135deg,#e8f0ff 0%,#f0f4ff 50%,#e4edff 100%)",
    "--gradient-card":   "linear-gradient(145deg,rgba(255,255,255,0.95),rgba(240,244,255,0.9))",
    "--gradient-accent": "linear-gradient(135deg,#2563eb,#0891b2)",
    "--shadow-card":     "0 4px 24px rgba(100,120,200,0.12)",
    "--shadow-glow":     "0 0 20px rgba(37,99,235,0.15)",
    "--plotly-bg":       "#ffffff",
    "--plotly-paper":    "#f7f9ff",
    "--plotly-text":     "#0f1729",
    "--plotly-grid":     "rgba(100,120,200,0.10)",
}

AQI_COLORS = {
    "Good":      "#10b981",
    "Moderate":  "#f59e0b",
    "Unhealthy for Sensitive": "#f97316",
    "Unhealthy": "#ef4444",
    "Very Poor": "#8b5cf6",
    "Hazardous": "#7f1d1d",
}


def get_tokens(theme: str) -> dict:
    return DARK_TOKENS if theme == "Dark" else LIGHT_TOKENS


def inject_css(theme: str):
    t = get_tokens(theme)
    vars_css = "\n".join(f"    {k}: {v};" for k, v in t.items())

    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
{vars_css}
}}

html, body, [data-testid="stAppViewContainer"] {{
    background: var(--bg-base) !important;
    font-family: 'Inter', sans-serif !important;
    color: var(--text-primary) !important;
}}
[data-testid="stMain"] {{
    background: var(--bg-base) !important;
}}
[data-testid="block-container"] {{
    padding: 1rem 2rem 2rem !important;
    max-width: 1400px !important;
}}

[data-testid="stSidebar"] {{
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 4px 0 24px rgba(0,0,0,0.3) !important;
}}
[data-testid="stSidebar"] > div:first-child {{
    padding-top: 0 !important;
}}

#MainMenu, footer, [data-testid="stHeader"] {{ display:none !important; }}
[data-testid="stDecoration"] {{ display:none !important; }}

h1 {{ font-size: 2rem !important; font-weight: 800 !important; letter-spacing: -0.02em !important; color: var(--text-primary) !important; }}
h2 {{ font-size: 1.4rem !important; font-weight: 700 !important; letter-spacing: -0.01em !important; color: var(--text-primary) !important; }}
h3 {{ font-size: 1.1rem !important; font-weight: 600 !important; color: var(--text-primary) !important; }}
p, li {{ color: var(--text-secondary) !important; line-height: 1.65 !important; }}

[data-testid="stMetric"] {{
    background: var(--gradient-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.2rem 1.4rem !important;
    box-shadow: var(--shadow-card) !important;
    transition: border-color 0.25s, box-shadow 0.25s, transform 0.2s !important;
    backdrop-filter: blur(10px) !important;
}}
[data-testid="stMetric"]:hover {{
    border-color: var(--border-hover) !important;
    box-shadow: var(--shadow-glow), var(--shadow-card) !important;
    transform: translateY(-2px) !important;
}}
[data-testid="stMetricLabel"] {{
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    color: var(--text-muted) !important;
}}
[data-testid="stMetricValue"] {{
    font-size: 1.9rem !important;
    font-weight: 800 !important;
    color: var(--text-primary) !important;
}}
[data-testid="stMetricDelta"] {{ font-size: 0.8rem !important; font-weight: 600 !important; }}

.stButton > button {{
    background: var(--gradient-accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.4rem !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    cursor: pointer !important;
    transition: opacity 0.2s, transform 0.15s, box-shadow 0.2s !important;
    box-shadow: 0 4px 14px rgba(59,130,246,0.35) !important;
}}
.stButton > button:hover {{
    opacity: 0.92 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(59,130,246,0.5) !important;
}}

[data-testid="stTabs"] [role="tablist"] {{
    background: var(--bg-elevated) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border: 1px solid var(--border) !important;
    gap: 2px !important;
}}
[data-testid="stTabs"] [role="tab"] {{
    border-radius: 9px !important;
    padding: 0.45rem 1.1rem !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: var(--text-secondary) !important;
    transition: all 0.2s !important;
    border: none !important;
}}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background: var(--gradient-accent) !important;
    color: #fff !important;
    box-shadow: 0 2px 8px rgba(59,130,246,0.4) !important;
}}

[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {{
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
    font-size: 0.88rem !important;
    transition: border-color 0.2s !important;
}}

[data-testid="stSlider"] [role="slider"] {{
    background: var(--accent-blue) !important;
    border: 2px solid #fff !important;
    box-shadow: 0 0 10px rgba(59,130,246,0.6) !important;
}}

[data-testid="stDataFrame"] {{
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}}

[data-testid="stExpander"] {{
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}}
[data-testid="stExpander"] summary {{
    font-weight: 600 !important;
    color: var(--text-primary) !important;
}}

[data-testid="stProgress"] > div > div {{
    background: var(--gradient-accent) !important;
    border-radius: 999px !important;
}}

.section-header {{
    display: flex; align-items: center; gap: 10px;
    margin: 1.8rem 0 1rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid var(--border);
}}
.section-header .sh-icon {{
    width: 32px; height: 32px; border-radius: 8px;
    background: var(--gradient-accent);
    display: flex; align-items: center; justify-content: center;
    font-size: 15px;
}}
.section-header .sh-title {{
    font-size: 1rem; font-weight: 700;
    color: var(--text-primary); letter-spacing: -0.01em;
}}
.section-header .sh-sub {{
    font-size: 0.75rem; color: var(--text-muted); font-weight: 400;
}}

.metric-pill {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 10px; border-radius: 999px;
    font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.04em; text-transform: uppercase;
}}
.pill-green  {{ background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid rgba(16,185,129,0.3); }}
.pill-red    {{ background: rgba(239,68,68,0.15);  color: #ef4444; border: 1px solid rgba(239,68,68,0.3); }}
.pill-orange {{ background: rgba(245,158,11,0.15); color: #f59e0b; border: 1px solid rgba(245,158,11,0.3); }}
.pill-blue   {{ background: rgba(59,130,246,0.15); color: #3b82f6; border: 1px solid rgba(59,130,246,0.3); }}
.pill-purple {{ background: rgba(139,92,246,0.15); color: #8b5cf6; border: 1px solid rgba(139,92,246,0.3); }}

.info-card {{
    background: var(--gradient-card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.4rem;
    box-shadow: var(--shadow-card);
    backdrop-filter: blur(8px);
    transition: border-color 0.25s, box-shadow 0.25s, transform 0.2s;
    margin-bottom: 0.8rem;
}}
.info-card:hover {{
    border-color: var(--border-hover);
    box-shadow: var(--shadow-glow);
    transform: translateY(-2px);
}}

.hero-banner {{
    background: var(--gradient-hero);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.5rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative; overflow: hidden;
}}
.hero-banner::before {{
    content: '';
    position: absolute; top: -40%; right: -10%;
    width: 400px; height: 400px; border-radius: 50%;
    background: radial-gradient(circle, rgba(59,130,246,0.12) 0%, transparent 70%);
    pointer-events: none;
}}
.hero-banner::after {{
    content: '';
    position: absolute; bottom: -30%; left: -5%;
    width: 300px; height: 300px; border-radius: 50%;
    background: radial-gradient(circle, rgba(6,182,212,0.08) 0%, transparent 70%);
    pointer-events: none;
}}

.aqi-badge {{
    display: inline-flex; align-items: center; gap: 7px;
    padding: 6px 16px; border-radius: 999px;
    font-size: 0.82rem; font-weight: 700;
    letter-spacing: 0.03em;
}}

.stat-card {{
    background: var(--gradient-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.2rem;
    text-align: center;
    transition: all 0.25s;
    margin-bottom: 0.5rem;
}}
.stat-card:hover {{
    border-color: var(--border-hover);
    box-shadow: var(--shadow-glow);
    transform: translateY(-2px);
}}
.stat-card .sc-val {{
    font-size: 2rem; font-weight: 800; color: var(--text-primary);
    line-height: 1.1; margin: 0.3rem 0;
}}
.stat-card .sc-label {{
    font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.08em; color: var(--text-muted);
}}
.stat-card .sc-delta {{
    font-size: 0.75rem; font-weight: 600; margin-top: 4px;
}}

.timeline-item {{
    display: flex; gap: 14px; margin-bottom: 1rem; align-items: flex-start;
}}
.timeline-dot {{
    width: 36px; height: 36px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; font-weight: 700;
    background: var(--gradient-accent);
    box-shadow: 0 4px 12px rgba(59,130,246,0.35);
}}
.timeline-content {{ flex: 1; }}
.timeline-title {{ font-weight: 700; font-size: 0.9rem; color: var(--text-primary); }}
.timeline-desc  {{ font-size: 0.8rem; color: var(--text-muted); margin-top: 2px; }}

.fairness-tier {{
    background: var(--gradient-card);
    border: 1px solid var(--border);
    border-radius: 14px; padding: 1.2rem;
    transition: all 0.25s;
    margin-bottom: 0.5rem;
}}
.fairness-tier:hover {{ border-color: var(--border-hover); transform: translateY(-2px); }}

.notification-bar {{
    background: linear-gradient(90deg, rgba(59,130,246,0.15), rgba(6,182,212,0.1));
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: 10px; padding: 0.65rem 1.2rem;
    font-size: 0.8rem; color: var(--text-secondary);
    display: flex; align-items: center; gap: 8px;
    margin-bottom: 1rem;
}}

.feature-card {{
    background: var(--gradient-card);
    border: 1px solid var(--border);
    border-radius: 14px; padding: 1.1rem;
    display: flex; gap: 12px; align-items: flex-start;
    transition: all 0.25s;
    margin-bottom: 0.6rem;
}}
.feature-card:hover {{ border-color: var(--border-hover); box-shadow: var(--shadow-glow); }}
.feature-icon {{
    width: 38px; height: 38px; border-radius: 10px;
    background: var(--gradient-accent);
    display: flex; align-items: center; justify-content: center;
    font-size: 17px; flex-shrink: 0;
}}

.progress-bar-wrap {{ background: var(--bg-elevated); border-radius: 999px; height: 7px; overflow: hidden; margin: 4px 0; }}
.progress-bar-fill {{ height: 100%; border-radius: 999px; background: var(--gradient-accent); }}

@keyframes shimmer {{
    0%   {{ background-position: -1000px 0; }}
    100% {{ background-position: 1000px 0; }}
}}
.skeleton {{
    background: linear-gradient(90deg, var(--bg-elevated) 25%, var(--bg-overlay) 50%, var(--bg-elevated) 75%);
    background-size: 1000px 100%;
    animation: shimmer 2s infinite;
    border-radius: 8px; height: 20px; margin: 4px 0;
}}

@keyframes pulse {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50%       {{ opacity: 0.6; transform: scale(1.3); }}
}}
.pulse-dot {{
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--accent-green);
    animation: pulse 2s infinite;
    display: inline-block;
}}

::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: var(--bg-surface); }}
::-webkit-scrollbar-thumb {{ background: var(--border-hover); border-radius: 3px; }}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def plotly_theme(theme: str) -> dict:
    t = get_tokens(theme)
    return dict(
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor =t["--plotly-bg"],
        font_color   =t["--plotly-text"],
        font_family  ="Inter, sans-serif",
        colorway     =["#3b82f6","#06b6d4","#10b981","#f59e0b","#ef4444","#8b5cf6","#f97316"],
        xaxis=dict(gridcolor=t["--plotly-grid"], zerolinecolor=t["--plotly-grid"],
                   showgrid=True, linecolor=t["--border"], tickfont=dict(size=11)),
        yaxis=dict(gridcolor=t["--plotly-grid"], zerolinecolor=t["--plotly-grid"],
                   showgrid=True, linecolor=t["--border"], tickfont=dict(size=11)),
        margin=dict(l=50, r=20, t=50, b=50),
    )


def apply_plotly_theme(fig, theme: str):
    t = plotly_theme(theme)
    fig.update_layout(
        paper_bgcolor=t["paper_bgcolor"],
        plot_bgcolor =t["plot_bgcolor"],
        font=dict(family=t["font_family"], color=t["font_color"]),
        xaxis=t["xaxis"], yaxis=t["yaxis"],
        margin=t["margin"],
        colorway=t["colorway"],
    )
    return fig


def gauge_chart(value: float, title: str, min_val: float, max_val: float, theme: str,
                thresholds: list = None) -> go.Figure:
    t = get_tokens(theme)
    if thresholds is None:
        thresholds = [
            (0,   50,  "#10b981"),
            (50,  100, "#f59e0b"),
            (100, 150, "#f97316"),
            (150, 200, "#ef4444"),
            (200, 300, "#8b5cf6"),
            (300, 500, "#7f1d1d"),
        ]
    steps = [dict(range=[lo, hi], color=col) for lo, hi, col in thresholds]
    active_col = "#ef4444"
    for lo, hi, col in thresholds:
        if lo <= value <= hi:
            active_col = col
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(size=13, color=t["--text-secondary"])),
        number=dict(font=dict(size=36, color=t["--text-primary"], family="Inter")),
        gauge=dict(
            axis=dict(range=[min_val, max_val], tickwidth=1,
                      tickcolor=t["--text-muted"],
                      tickfont=dict(size=10, color=t["--text-muted"])),
            bar=dict(color=active_col, thickness=0.25),
            bgcolor=t["--bg-elevated"],
            borderwidth=1, bordercolor=t["--border"],
            steps=steps,
            threshold=dict(line=dict(color=active_col, width=3), thickness=0.75, value=value),
        ),
    ))
    fig.update_layout(
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor =t["--plotly-bg"],
        font=dict(family="Inter, sans-serif", color=t["--text-primary"]),
        height=260, margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def radar_chart(categories: list, values: list, title: str, theme: str) -> go.Figure:
    t = get_tokens(theme)
    fig = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(59,130,246,0.15)",
        line=dict(color=t["--accent-blue"], width=2.5),
        marker=dict(size=7, color=t["--accent-blue"]),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor=t["--bg-elevated"],
            radialaxis=dict(visible=True, range=[0, 1],
                           gridcolor=t["--border"], tickfont=dict(size=9)),
            angularaxis=dict(gridcolor=t["--border"],
                             tickfont=dict(size=11, color=t["--text-secondary"])),
        ),
        paper_bgcolor=t["--plotly-bg"],
        plot_bgcolor =t["--plotly-bg"],
        font=dict(family="Inter", color=t["--text-primary"]),
        title=dict(text=title, font=dict(size=13)),
        height=280, margin=dict(l=30, r=30, t=50, b=30),
        showlegend=False,
    )
    return fig


def section_header(icon: str, title: str, subtitle: str = ""):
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
    if aqi <= 50:   return "Good",         "#10b981"
    if aqi <= 100:  return "Moderate",     "#f59e0b"
    if aqi <= 150:  return "Unhealthy for Sensitive", "#f97316"
    if aqi <= 200:  return "Unhealthy",    "#ef4444"
    if aqi <= 300:  return "Very Poor",    "#8b5cf6"
    return "Hazardous", "#7f1d1d"


def aqi_badge_html(aqi: float) -> str:
    cat, col = aqi_category_color(aqi)
    return (f'<span class="aqi-badge" style="background:rgba(0,0,0,0.0);'
            f'border:1.5px solid {col};color:{col};">'
            f'&#9679; {cat}</span>')


def hex_to_rgba(hex_code: str, alpha: float = 0.2) -> str:
    """Safely converts a 6-character hex color to a standard Plotly rgba string."""
    clean_hex = str(hex_code).lstrip("#")
    if len(clean_hex) >= 6:
        r = int(clean_hex[0:2], 16)
        g = int(clean_hex[2:4], 16)
        b = int(clean_hex[4:6], 16)
        return f"rgba({r}, {g}, {b}, {alpha})"
    return str(hex_code)

