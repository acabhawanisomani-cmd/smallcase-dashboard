"""
Master Smallcase Dashboard
A professional portfolio management tool for Research Analysts.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import io
import re
import database as db
import finance as fin

# ── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Smallcase Dashboard",
    page_icon="🙏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Database connectivity guard ─────────────────────────────────────────────
# If the database could not be reached at startup, show the real error clearly
# instead of letting the app crash to a blank "Oh no" page.
if getattr(db, "INIT_ERROR", None):
    st.error("🚨 Cannot connect to the database.")
    st.markdown(
        "The app started, but it could not reach your Neon PostgreSQL database. "
        "Your data is safe in Neon — this is only a connection problem.\n\n"
        "**Most likely fix:** the `DATABASE_URL` in **Streamlit → Settings → Secrets** "
        "doesn't match your current Neon database. Copy the **pooled** connection string "
        "from Neon's **Connect** dialog and paste it into the Streamlit secret."
    )
    st.markdown("**Exact error from the database driver:**")
    st.code(db.INIT_ERROR, language="text")
    st.stop()

# ── Password Protection ────────────────────────────────────────────────────

def check_password():
    """Returns True if the user has entered the correct password."""

    def password_entered():
        """Check if entered password is correct."""
        if st.session_state.get("password") == st.secrets.get("APP_PASSWORD", "Hare@Krishna108"):
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Don't store password
        else:
            st.session_state["password_correct"] = False

    if st.session_state.get("password_correct", False):
        return True

    # Show login screen
    st.markdown("""
    <div style="display: flex; justify-content: center; align-items: center; min-height: 60vh;">
        <div style="text-align: center;">
            <h1 style="font-size: 4rem;">🙏</h1>
            <h2>Smallcase Dashboard</h2>
            <p style="color: #888;">Enter password to continue</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        st.text_input("Password", type="password", key="password", on_change=password_entered)
        if "password_correct" in st.session_state and not st.session_state["password_correct"]:
            st.error("❌ Incorrect password")
    return False


if not check_password():
    st.stop()

# ── Krishna-Themed Custom CSS ──────────────────────────────────────────────

st.markdown("""
<style>
    /* ── Main background: Deep Krishna blue with subtle radial glow ── */
    .stApp {
        background: radial-gradient(ellipse at 20% 50%, #0a1628 0%, #060d1a 40%, #030812 100%) !important;
    }
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; width: 100%; height: 100%;
        background:
            radial-gradient(circle at 85% 15%, rgba(212, 175, 55, 0.04) 0%, transparent 40%),
            radial-gradient(circle at 10% 80%, rgba(0, 128, 128, 0.05) 0%, transparent 35%),
            radial-gradient(circle at 50% 50%, rgba(30, 60, 114, 0.08) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }

    /* ── Sidebar: Deep royal blue with gold top accent ── */
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1a3a 0%, #091225 40%, #060d1a 100%) !important;
        border-right: 1px solid rgba(212, 175, 55, 0.15);
    }
    div[data-testid="stSidebar"]::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; height: 3px;
        background: linear-gradient(90deg, #d4af37, #f0d060, #d4af37);
    }

    /* ── Sidebar navigation: compact, left-aligned, single-line ── */
    div[data-testid="stSidebar"] .stButton > button {
        background: transparent;
        border: 1px solid transparent;
        border-radius: 7px;
        color: #cfd8e3;
        font-size: 13.5px;
        font-weight: 500;
        line-height: 1.25;
        padding: 6px 10px;
        min-height: 0;
        height: auto;
        margin: 1px 0;
        text-align: left;
        justify-content: flex-start;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        transition: background .12s ease, border-color .12s ease;
    }
    /* The label lives in a <p> inside the button; it needs its own overflow
       rules (and min-width:0 to be allowed to shrink inside the flex button)
       or long folio names clip mid-word with no ellipsis. */
    div[data-testid="stSidebar"] .stButton > button p {
        display: block;
        width: 100%;
        min-width: 0;
        max-width: 100%;
        text-align: left;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 13.5px;
        line-height: 1.3;
        margin: 0;
    }
    div[data-testid="stSidebar"] .stButton > button > div {
        width: 100%;
        min-width: 0;
        justify-content: flex-start;
    }
    div[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(212, 175, 55, 0.09);
        border-color: rgba(212, 175, 55, 0.28);
        color: #f0d060;
    }
    /* Active item — gold left rail.
       Streamlit's own primary-button styles are highly specific (emotion
       classes), so these need !important to win. */
    div[data-testid="stSidebar"] .stButton > button[kind="primary"],
    div[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
        background: rgba(212, 175, 55, 0.14) !important;
        background-color: rgba(212, 175, 55, 0.14) !important;
        background-image: none !important;
        border: 1px solid rgba(212, 175, 55, 0.40) !important;
        border-left: 3px solid #d4af37 !important;
        color: #f5e6a8 !important;
        font-weight: 600 !important;
        box-shadow: none !important;
    }
    div[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
    div[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] p {
        color: #f5e6a8 !important;
    }
    div[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover,
    div[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"]:hover {
        background: rgba(212, 175, 55, 0.22) !important;
        background-color: rgba(212, 175, 55, 0.22) !important;
        border-color: rgba(212, 175, 55, 0.55) !important;
        color: #ffe9a8 !important;
    }

    /* Group expander headers */
    div[data-testid="stSidebar"] details {
        border: none !important;
        background: transparent !important;
        margin-bottom: 2px;
    }
    div[data-testid="stSidebar"] summary {
        font-size: 11px !important;
        font-weight: 700 !important;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        color: #8a97a8 !important;
        padding: 4px 6px !important;
    }
    div[data-testid="stSidebar"] summary:hover { color: #d4af37 !important; }
    /* Tighten the vertical rhythm of stacked nav items */
    div[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] { gap: 0.15rem; }

    /* ── Metric cards: Peacock feather inspired gradient ── */
    .metric-card {
        background: linear-gradient(135deg, #0b1a3a 0%, #0f2244 50%, #112a4a 100%);
        border-radius: 14px;
        padding: 22px;
        text-align: center;
        border: 1px solid rgba(212, 175, 55, 0.2);
        margin-bottom: 10px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(212, 175, 55, 0.08);
        position: relative;
        overflow: hidden;
    }
    .metric-card::after {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; height: 2px;
        background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.5), transparent);
    }
    .metric-card h3 {
        color: #c4a44a;
        font-size: 12px;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    .metric-card .value {
        font-size: 28px;
        font-weight: 700;
        margin: 10px 0 0;
    }

    /* ── P/L colors ── */
    .profit { color: #00e676 !important; }
    .loss { color: #ff5252 !important; }
    .neutral { color: #e8dcc8 !important; }

    /* ── Warning flags ── */
    .flag-warning {
        background: rgba(255, 82, 82, 0.1);
        border: 1px solid rgba(255, 82, 82, 0.4);
        border-radius: 8px;
        padding: 10px 15px;
        margin: 5px 0;
        color: #ff8a80;
    }

    /* ── Tab styling: Royal blue with gold hover ── */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, #0b1a3a, #0f2244) !important;
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
        border: 1px solid rgba(212, 175, 55, 0.15) !important;
        color: #c4a44a !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        border-color: rgba(212, 175, 55, 0.4) !important;
        background: linear-gradient(135deg, #0f2244, #153060) !important;
    }
    .stTabs [aria-selected="true"] {
        border-bottom: 2px solid #d4af37 !important;
        color: #f0d060 !important;
    }

    /* ── Headings: Gold color ── */
    h1, h2, h3 {
        color: #e8dcc8 !important;
    }
    h1 { text-shadow: 0 0 30px rgba(212, 175, 55, 0.15); }

    /* ── Data tables ── */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid rgba(212, 175, 55, 0.12) !important;
    }

    /* ── Buttons: Gold accent ── */
    .stButton > button {
        background: linear-gradient(135deg, #0f2244 0%, #1a3366 100%) !important;
        border: 1px solid rgba(212, 175, 55, 0.3) !important;
        color: #e8dcc8 !important;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        border-color: #d4af37 !important;
        box-shadow: 0 0 15px rgba(212, 175, 55, 0.2);
        background: linear-gradient(135deg, #1a3366 0%, #244080 100%) !important;
    }

    /* ── Input fields ── */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        border-color: rgba(212, 175, 55, 0.2) !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: rgba(212, 175, 55, 0.5) !important;
        box-shadow: 0 0 8px rgba(212, 175, 55, 0.15) !important;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #0b1a3a, #0f2244) !important;
        border: 1px solid rgba(212, 175, 55, 0.15) !important;
        border-radius: 10px !important;
        color: #c4a44a !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #060d1a; }
    ::-webkit-scrollbar-thumb { background: rgba(212, 175, 55, 0.3); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(212, 175, 55, 0.5); }

    /* ── Radio buttons in sidebar ── */
    div[data-testid="stSidebar"] .stRadio label {
        color: #c4a44a !important;
    }

    /* ── Separator lines ── */
    hr {
        border-color: rgba(212, 175, 55, 0.12) !important;
    }

    /* ── Om symbol watermark ── */
    .krishna-watermark {
        position: fixed;
        bottom: 20px;
        right: 30px;
        font-size: 60px;
        opacity: 0.04;
        color: #d4af37;
        pointer-events: none;
        z-index: 0;
        font-family: serif;
    }
</style>

<!-- Subtle Om watermark -->
<div class="krishna-watermark">&#x0950;</div>
""", unsafe_allow_html=True)


# ── Helper Functions ────────────────────────────────────────────────────────

def metric_card(label: str, value: str, css_class: str = "neutral"):
    st.markdown(f"""
    <div class="metric-card">
        <h3>{label}</h3>
        <div class="value {css_class}">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def format_inr(amount: float) -> str:
    """Format number in Indian Rupee style."""
    if abs(amount) >= 1e7:
        return f"₹{amount / 1e7:,.2f} Cr"
    if abs(amount) >= 1e5:
        return f"₹{amount / 1e5:,.2f} L"
    return f"₹{amount:,.2f}"


def color_pnl(val):
    if isinstance(val, (int, float)):
        if val > 0:
            return "color: #00e676"
        elif val < 0:
            return "color: #ff5252"
    return ""


# ── Insight strip ───────────────────────────────────────────────────────────

def _insight_card(title: str, headline: str, sub: str, tone: str = "neutral"):
    """Small card used by the insight strip. `tone` drives the accent colour."""
    accent = {"profit": "#00e676", "loss": "#ff5252",
              "warn": "#ffca28", "neutral": "#8899a6"}.get(tone, "#8899a6")
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.07);
                border-left:3px solid {accent}; border-radius:8px;
                padding:10px 14px; height:100%;">
      <div style="font-size:10px; letter-spacing:1.4px; text-transform:uppercase;
                  color:#8899a6; margin-bottom:4px;">{title}</div>
      <div style="font-size:15px; font-weight:600; color:{accent}; line-height:1.3;">{headline}</div>
      <div style="font-size:11px; color:#aab8c2; margin-top:2px;">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def render_insight_strip(table: pd.DataFrame):
    """At-a-glance callouts above the holdings table: today's movers, best/worst
    holding, and anything that needs attention (stop losses, concentration)."""
    if table.empty:
        return

    live = table[table["% Chg"] != 0]
    priced = table[table["Invested Amount"] > 0]

    c1, c2, c3, c4 = st.columns(4)

    # Today's biggest mover (up)
    with c1:
        if not live.empty:
            top = live.loc[live["% Chg"].idxmax()]
            tone = "profit" if top["% Chg"] > 0 else "loss"
            _insight_card("Today's Top Gainer",
                          f"{top['Scrip Name'][:22]}  {top['% Chg']:+.2f}%",
                          f"₹{top['Today Chg']:+,.2f} per share", tone)
        else:
            _insight_card("Today's Top Gainer", "—", "Live prices unavailable")

    # Today's biggest mover (down)
    with c2:
        if not live.empty:
            bot = live.loc[live["% Chg"].idxmin()]
            tone = "loss" if bot["% Chg"] < 0 else "profit"
            _insight_card("Today's Top Loser",
                          f"{bot['Scrip Name'][:22]}  {bot['% Chg']:+.2f}%",
                          f"₹{bot['Today Chg']:+,.2f} per share", tone)
        else:
            _insight_card("Today's Top Loser", "—", "Live prices unavailable")

    # Best holding by P/L %
    with c3:
        if not priced.empty:
            best = priced.loc[priced["P/L %"].idxmax()]
            _insight_card("Best Holding",
                          f"{best['Scrip Name'][:22]}  {best['P/L %']:+.1f}%",
                          f"{format_inr(best['P/L'])} gain",
                          "profit" if best["P/L"] >= 0 else "loss")
        else:
            _insight_card("Best Holding", "—", "No priced holdings")

    # Needs attention: SL hits, then concentration, else worst drag
    with c4:
        sl_hits = table[table["_sl_triggered"]] if "_sl_triggered" in table.columns else pd.DataFrame()
        heavy = table[table["Weightage %"] > 15]
        if not sl_hits.empty:
            names = ", ".join(sl_hits["Scrip Name"].head(2).tolist())
            _insight_card("Needs Attention",
                          f"🚨 {len(sl_hits)} stop-loss hit",
                          names[:44], "loss")
        elif not heavy.empty:
            h = heavy.loc[heavy["Weightage %"].idxmax()]
            _insight_card("Needs Attention",
                          f"⚠️ {h['Scrip Name'][:18]} is {h['Weightage %']:.1f}%",
                          f"{len(heavy)} position(s) above 15%", "warn")
        elif not priced.empty:
            worst = priced.loc[priced["P/L"].idxmin()]
            if worst["P/L"] < 0:
                _insight_card("Biggest Drag",
                              f"{worst['Scrip Name'][:22]}  {worst['P/L %']:+.1f}%",
                              f"{format_inr(worst['P/L'])}", "loss")
            else:
                _insight_card("Needs Attention", "✅ All clear",
                              "No stop-loss or concentration flags", "profit")
        else:
            _insight_card("Needs Attention", "—", "")


# ── Portfolio charts ────────────────────────────────────────────────────────

_CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="#e0e0e0", margin=dict(t=30, b=30, l=10, r=10),
)


def render_portfolio_charts(table: pd.DataFrame):
    """P/L contribution by stock + allocation treemap."""
    if table.empty:
        return

    ch1, ch2 = st.columns(2)

    with ch1:
        st.markdown("**P/L Contribution by Stock**")
        d = table[["Scrip Name", "P/L"]].copy()
        d = d[d["P/L"] != 0].sort_values("P/L")
        if d.empty:
            st.caption("No profit/loss to show yet.")
        else:
            fig = go.Figure(go.Bar(
                x=d["P/L"], y=d["Scrip Name"], orientation="h",
                marker_color=["#ff5252" if v < 0 else "#00e676" for v in d["P/L"]],
                hovertemplate="%{y}<br>₹%{x:,.0f}<extra></extra>",
            ))
            fig.update_layout(
                **_CHART_LAYOUT,
                height=max(260, 26 * len(d)),
                xaxis=dict(title="P/L (₹)", showgrid=True, gridcolor="#2d2d44",
                           zerolinecolor="#4a4a6a"),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig, use_container_width=True)

    with ch2:
        st.markdown("**Allocation** — size = market value, colour = return")
        d = table[table["Market Value"] > 0][
            ["Scrip Name", "Market Value", "P/L %", "P/L"]].copy()
        if d.empty:
            st.caption("No holdings to show yet.")
        else:
            fig = px.treemap(
                d, path=["Scrip Name"], values="Market Value",
                color="P/L %", color_continuous_scale=["#ff5252", "#37474f", "#00e676"],
                color_continuous_midpoint=0,
                custom_data=["P/L %", "P/L"],
            )
            fig.update_traces(
                texttemplate="%{label}<br>%{customdata[0]:+.1f}%",
                hovertemplate="%{label}<br>Value ₹%{value:,.0f}"
                              "<br>Return %{customdata[0]:+.2f}%"
                              "<br>P/L ₹%{customdata[1]:,.0f}<extra></extra>",
            )
            fig.update_layout(**_CHART_LAYOUT, height=max(260, 26 * len(d)),
                              coloraxis_colorbar=dict(title="Return %"))
            st.plotly_chart(fig, use_container_width=True)


# ── Excel export ────────────────────────────────────────────────────────────

EXPORT_COLS = ["Scrip Name", "Ticker", "Weightage %", "Units", "Buy Date",
               "Buy Price", "Current Price", "Invested Amount", "Market Value",
               "P/L", "P/L %", "Days Held", "XIRR %"]


def build_portfolio_excel(table: pd.DataFrame, sc_name: str,
                          summary: dict) -> bytes | None:
    """Formatted single-sheet Excel statement. Returns None if openpyxl absent."""
    try:
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except Exception:
        return None

    cols = [c for c in EXPORT_COLS if c in table.columns]
    df = table[cols].copy()

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        # Table starts below a title + summary block
        start_row = len(summary) + 4
        df.to_excel(writer, index=False, sheet_name="Portfolio", startrow=start_row)
        ws = writer.sheets["Portfolio"]

        gold = Font(bold=True, size=14, color="B8860B")
        ws.cell(row=1, column=1, value=f"{sc_name} — Portfolio Statement").font = gold
        ws.cell(row=2, column=1,
                value=f"As on {datetime.now().strftime('%d %b %Y, %I:%M %p')}").font = \
            Font(size=9, italic=True, color="808080")

        # Summary block
        for i, (k, v) in enumerate(summary.items()):
            r = 4 + i
            ws.cell(row=r, column=1, value=k).font = Font(bold=True)
            ws.cell(row=r, column=2, value=v)

        # Header row styling
        hdr_row = start_row + 1
        head_fill = PatternFill("solid", fgColor="1F3864")
        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=hdr_row, column=c)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = head_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # Number formats + red/green P/L
        money = '#,##0.00'
        pct = '0.00"%"'
        fmt_map = {"Buy Price": money, "Current Price": money,
                   "Invested Amount": money, "Market Value": money, "P/L": money,
                   "Weightage %": pct, "P/L %": pct, "XIRR %": pct, "Units": '#,##0.00'}
        for ci, name in enumerate(cols, start=1):
            if name in fmt_map:
                for r in range(hdr_row + 1, hdr_row + 1 + len(df)):
                    ws.cell(row=r, column=ci).number_format = fmt_map[name]
            if name in ("P/L", "P/L %", "XIRR %"):
                for r in range(hdr_row + 1, hdr_row + 1 + len(df)):
                    cell = ws.cell(row=r, column=ci)
                    if isinstance(cell.value, (int, float)):
                        cell.font = Font(color="008000" if cell.value >= 0 else "CC0000")

        # Totals row
        tot_row = hdr_row + len(df) + 1
        ws.cell(row=tot_row, column=1, value="TOTAL").font = Font(bold=True)
        for ci, name in enumerate(cols, start=1):
            if name in ("Invested Amount", "Market Value", "P/L"):
                col = get_column_letter(ci)
                cell = ws.cell(row=tot_row, column=ci)
                cell.value = f"=SUM({col}{hdr_row+1}:{col}{hdr_row+len(df)})"
                cell.font = Font(bold=True)
                cell.number_format = money

        # Column widths + frozen header
        for ci, name in enumerate(cols, start=1):
            longest = max([len(str(name))] +
                          [len(str(v)) for v in df[name].head(60).tolist()])
            ws.column_dimensions[get_column_letter(ci)].width = min(max(longest + 2, 11), 34)
        ws.freeze_panes = ws.cell(row=hdr_row + 1, column=1)

    buf.seek(0)
    return buf.getvalue()


SMALLCASE_GROUP = "smallcase"   # groups whose investable amount follows the platform rule


APP_GROUP = "app recommendations"   # folios that carry a call book
STATUS_COLOR = {"BUY": "#00e676", "HOLD": "#ffca28",
                "PARTIAL PROFIT BOOKING": "#40c4ff", "SELL": "#ff5252"}


def is_app_folio(sc: dict) -> bool:
    return (sc.get("group_name") or "").strip().lower() == APP_GROUP


def stars_str(n) -> str:
    """7 → '★★★★★★★' ; 0/blank → '—'."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return "—"
    return "★" * n if n > 0 else "—"


def _safe_int(v, default=0) -> int:
    try:
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return default
        return int(v)
    except (TypeError, ValueError):
        return default


def uses_min_investable(sc: dict) -> bool:
    return (sc.get("group_name") or "").strip().lower() == SMALLCASE_GROUP


def smallcase_min_investable(holdings_df: pd.DataFrame) -> dict | None:
    """Smallcase platform's minimum investment amount.

    Every constituent must be buyable as at least one share, so each stock
    needs  CMP / weight  of capital; the largest of those is the minimum.
    LIQUIDCASE is excluded: its weight here is our cash-sweep residual (often a
    fraction of a percent), which would otherwise inflate the figure absurdly.
    """
    if holdings_df is None or holdings_df.empty:
        return None
    h = holdings_df[(holdings_df["weightage"] > 0) &
                    (holdings_df["ticker"].str.upper() != db.RESIDUAL_TICKER)]
    if h.empty:
        return None
    live = fin.fetch_live_data(h["ticker"].tolist())
    best = None
    for _, r in h.iterrows():
        q = live.get(r["ticker"], fin._empty_quote())
        price = q["current_price"] if q["current_price"] > 0 else float(r["buy_price"] or 0)
        if price <= 0:
            continue
        need = price / (float(r["weightage"]) / 100)
        if best is None or need > best["amount"]:
            best = {"amount": need, "ticker": r["ticker"], "name": r["scrip_name"],
                    "price": price, "weight": float(r["weightage"])}
    if best:
        import math
        best["amount"] = float(math.ceil(best["amount"]))
    return best


def plan_add(units: float, avg: float, wt: float, add_wt: float, price: float,
             total_amount: float) -> dict:
    """Buy add_wt% more at price: new units and quantity-weighted average.

    The tranche is sized on the capital base the position itself was bought on
    (cost / weight), not on today's Investable Amount. That amount moves with
    the market, and mixing two bases gives the new shares the wrong quantity
    and so the wrong pull on the average.
    """
    base = units * avg / (wt / 100) if units > 0 and avg > 0 and wt > 0 else total_amount
    add_units = round(add_wt / 100 * base / price, 4)
    new_units = round(units + add_units, 4)
    cost = units * avg + add_units * price
    return {"add_units": add_units, "units": new_units, "wt": round(wt + add_wt, 4),
            "avg": round(cost / new_units, 2) if new_units > 0 else 0.0,
            "old_cost": units * avg, "add_cost": add_units * price}


def plan_reduce(units: float, wt: float, new_wt: float) -> dict:
    """Trim wt% to new_wt%: sells the same fraction of the shares held. The
    average buy price of what remains does not change."""
    left = round(units * new_wt / wt, 4) if wt > 0 else 0.0
    return {"units": left, "sold": round(units - left, 4)}


@st.cache_data(ttl=3600, show_spinner=False)
def _search_symbols(text: str) -> list[tuple[str, str]]:
    """Indian listings matching a company name: [(ticker, company)], one per
    company code. NSE is preferred and stored bare; BSE-only keeps '.BO'."""
    import requests
    resp = requests.get("https://query1.finance.yahoo.com/v1/finance/search",
                        params={"q": fin.clean_company_name(text) or text,
                                "quotesCount": 10, "newsCount": 0},
                        headers=fin._YHEADERS, timeout=10)
    resp.raise_for_status()
    found: dict[str, tuple[str, str]] = {}
    for q in resp.json().get("quotes", []):
        sym = str(q.get("symbol") or "").upper()
        if not sym.endswith((".NS", ".BO")):
            continue
        base = sym[:-3]
        base = base[:-3] if base.endswith("-SM") else base
        if base.endswith("-BL"):            # block-deal window, not a listing
            continue
        name = q.get("longname") or q.get("shortname") or base
        if sym.endswith(".NS") or base not in found:
            found[base] = (base if sym.endswith(".NS") else sym, name)
    return list(found.values())


def match_ticker(text: str) -> dict:
    """Turn what the user typed (symbol OR company name) into a priced ticker.

    Returns {ticker, name, options}. ticker is '' when nothing matched or when
    several companies did; it is never guessed between them, because e.g.
    'HEG LIMITED' matches both HEGRAPHITE and HEGAM.
    """
    text = str(text or "").strip().upper()
    hit = fin.resolve_ticker(text)
    if hit["ok"]:
        return {"ticker": text, "name": hit["name"], "options": []}
    try:
        options = _search_symbols(text)
    except Exception:
        options = []
    if len(options) == 1 and fin.resolve_ticker(options[0][0])["ok"]:
        return {"ticker": options[0][0], "name": options[0][1], "options": options}
    return {"ticker": "", "name": "", "options": options}


def show_ticker_problem(text: str, options: list):
    if options:
        st.error(f"**{text}** is not a ticker symbol. Enter the right one in the Ticker box: "
                 + ", ".join(f"**{t}** ({n})" for t, n in options[:6]))
    else:
        st.error(f"No live price found for **{text}**. Use the exchange symbol "
                 "(e.g. HIKAL, not HIKAL LTD), and add .BO for BSE-only stocks.")


def build_holdings_table(holdings_df: pd.DataFrame, total_amount: float,
                         is_design: bool = False) -> pd.DataFrame:
    """Build the full calculated holdings table with live data."""
    if holdings_df.empty:
        return pd.DataFrame()

    tickers = holdings_df["ticker"].tolist()
    live_data = fin.fetch_live_data(tickers)

    rows = []
    for _, h in holdings_df.iterrows():
        t = h["ticker"]
        ld = live_data.get(t, fin._empty_quote())
        current_price = ld["current_price"] if ld["current_price"] > 0 else h["buy_price"]

        if is_design:
            units = fin.calculate_units(h["weightage"], total_amount, current_price)
            buy_price = current_price
        else:
            units = h["units"]
            buy_price = h["buy_price"]

        invested = fin.calculate_invested_amount(units, buy_price)
        mkt_val = fin.calculate_market_value(units, current_price)
        pnl = fin.calculate_pnl(mkt_val, invested)
        pnl_pct = fin.calculate_pnl_pct(pnl, invested)
        days = fin.calculate_days_held(h["buy_date"]) if not is_design else 0
        xirr = fin.calculate_xirr(h["buy_date"], buy_price, units, current_price) if not is_design else None

        sl = float(h["stop_loss"]) if h.get("stop_loss") and float(h["stop_loss"]) > 0 else 0.0
        sl_triggered = sl > 0 and current_price <= sl

        rows.append({
            "ID": h["id"],
            "Scrip Name": h["scrip_name"],
            "Ticker": t,
            "Industry": h["industry"],
            "Weightage %": h["weightage"],
            "Units": round(units, 2),
            "Buy Date": h["buy_date"] if h["buy_date"] else "",
            "Buy Price": round(buy_price, 2),
            "Current Price": current_price,
            "Invested Amount": invested,
            "Market Value": mkt_val,
            "P/L": pnl,
            "P/L %": pnl_pct,
            "Days Held": days,
            "XIRR %": xirr if xirr is not None else "",
            "Today Chg": ld["today_change"],
            "% Chg": ld["pct_change"],
            "Stop Loss": sl if sl > 0 else "",
            "🚨 SL Hit": "🚨 SL HIT" if sl_triggered else "",
            "_sl_triggered": sl_triggered,   # internal flag for row highlight
            "_no_price": ld["current_price"] <= 0,   # showing cost, not market
            "Type": str(h.get("call_type") or "").replace("nan", ""),
            "Stars": _safe_int(h.get("star_rating")),
            "Status": str(h.get("call_status") or "BUY").replace("nan", "BUY"),
            "Target": float(h.get("target_price") or 0)
                      if not pd.isna(h.get("target_price") or 0) else 0.0,
            "Exit Date": h["exit_date"] if h["exit_date"] else "",
            "Exit Price": h["exit_price"] if h["exit_price"] else "",
        })

    return pd.DataFrame(rows)


# ── Work Tracker ────────────────────────────────────────────────────────────

WORK_LABEL = {"daily": "Daily", "weekly": "Weekly", "monthly": "Monthly"}
WORK_ICON = {"daily": "📅", "weekly": "🗓️", "monthly": "📆"}


def _work_available() -> bool:
    return hasattr(db, "get_work_tasks")


def period_key(freq: str, on: date | None = None) -> str:
    """Identifier for the current period of a recurring task."""
    d = on or date.today()
    if freq == "weekly":
        iso = d.isocalendar()
        return f"{iso[0]}-W{iso[1]:02d}"
    if freq == "monthly":
        return d.strftime("%Y-%m")
    return d.strftime("%Y-%m-%d")


def period_label(freq: str, on: date | None = None) -> str:
    """Human wording for the period a task is currently due in."""
    d = on or date.today()
    if freq == "weekly":
        start = d - timedelta(days=d.weekday())
        end = start + timedelta(days=6)
        return f"week of {start.strftime('%d %b')} – {end.strftime('%d %b')}"
    if freq == "monthly":
        return d.strftime("%B %Y")
    return d.strftime("%a, %d %b %Y")


def _prev_period_key(freq: str, back: int, on: date | None = None) -> str:
    d = on or date.today()
    if freq == "weekly":
        return period_key(freq, d - timedelta(weeks=back))
    if freq == "monthly":
        y, m = d.year, d.month - back
        while m <= 0:
            m += 12
            y -= 1
        return f"{y}-{m:02d}"
    return period_key(freq, d - timedelta(days=back))


def get_work_status(lookback: int = 3) -> dict:
    """Current-period status for every active task, plus recently missed ones."""
    try:
        tasks = db.get_work_tasks()
    except Exception:
        return {"tasks": [], "pending": [], "done": [], "missed": []}

    if not tasks:
        return {"tasks": [], "pending": [], "done": [], "missed": []}

    # Every period we care about: current + a few previous, per frequency
    keys = set()
    for t in tasks:
        f = t["frequency"]
        keys.add(period_key(f))
        for b in range(1, lookback + 1):
            keys.add(_prev_period_key(f, b))
    try:
        done = db.get_done_periods(sorted(keys))
    except Exception:
        done = set()

    pending, completed, missed = [], [], []
    for t in tasks:
        f = t["frequency"]
        cur_key = period_key(f)
        rec = {**t, "period_key": cur_key, "period_label": period_label(f)}
        if (t["id"], cur_key) in done:
            completed.append(rec)
        else:
            pending.append(rec)
            # how many immediately-preceding periods were also skipped
            miss = 0
            for b in range(1, lookback + 1):
                if (t["id"], _prev_period_key(f, b)) in done:
                    break
                miss += 1
            if miss:
                missed.append({**rec, "missed_periods": miss})

    order = {"daily": 0, "weekly": 1, "monthly": 2}
    pending.sort(key=lambda r: (order.get(r["frequency"], 9), r["title"].lower()))
    return {"tasks": tasks, "pending": pending, "done": completed, "missed": missed}


def work_pending_count() -> int:
    """Pending-task count for the sidebar badge. Never raises."""
    try:
        if not _work_available():
            return 0
        tasks = db.get_work_tasks()
        if not tasks:
            return 0
        keys = sorted({period_key(t["frequency"]) for t in tasks})
        done = db.get_done_periods(keys)
        return sum(1 for t in tasks
                   if (t["id"], period_key(t["frequency"])) not in done)
    except Exception:
        return 0


def render_work_banner():
    """Prominent alert of outstanding work — shown at the top of the dashboard."""
    if not _work_available():
        return
    status = get_work_status()
    pending = status["pending"]
    if not status["tasks"]:
        return

    if not pending:
        st.markdown(
            "<div style='background:rgba(0,230,118,.08);border:1px solid "
            "rgba(0,230,118,.35);border-left:4px solid #00e676;border-radius:8px;"
            "padding:10px 16px;margin-bottom:14px;'>"
            "<span style='color:#00e676;font-weight:700;'>✅ All work up to date</span>"
            "<span style='color:#8899a6;font-size:12.5px;margin-left:10px;'>"
            f"{len(status['done'])} task(s) completed for the current period</span>"
            "</div>", unsafe_allow_html=True)
        return

    missed_by_id = {m["id"]: m["missed_periods"] for m in status["missed"]}
    items = []
    for p in pending:
        extra = ""
        if missed_by_id.get(p["id"]):
            n = missed_by_id[p["id"]]
            unit = {"daily": "day", "weekly": "week", "monthly": "month"}[p["frequency"]]
            extra = (f"<span style='color:#ff5252;font-weight:700;'> · "
                     f"also missed {n} previous {unit}{'s' if n > 1 else ''}</span>")
        items.append(
            f"<li style='margin:3px 0;'>"
            f"<b style='color:#ffd54f;'>{WORK_ICON[p['frequency']]} "
            f"{WORK_LABEL[p['frequency']]}</b> — {p['title']} "
            f"<span style='color:#8899a6;font-size:12px;'>({p['period_label']})</span>"
            f"{extra}</li>")

    st.markdown(
        "<div style='background:rgba(255,202,40,.09);border:1px solid "
        "rgba(255,202,40,.4);border-left:4px solid #ffca28;border-radius:8px;"
        "padding:12px 18px;margin-bottom:14px;'>"
        f"<div style='color:#ffca28;font-weight:700;font-size:15px;margin-bottom:4px;'>"
        f"⚠️ {len(pending)} task(s) pending</div>"
        f"<ul style='margin:4px 0 0 18px;padding:0;color:#dbe4ee;font-size:13.5px;'>"
        + "".join(items) + "</ul></div>",
        unsafe_allow_html=True)


def render_work_tracker():
    st.title("✅ Work Tracker")
    st.caption("Recurring daily, weekly and monthly work. Completion is tracked "
               "per period — a daily task ticked today is due again tomorrow.")

    if not _work_available():
        st.error("✅ Work Tracker not loaded yet.")
        st.markdown(
            "The app is running a cached copy of `database.py` from before the "
            "work-tracker tables were added. It clears once Streamlit Cloud "
            "finishes rebuilding.\n\nIf it persists, open "
            "**Manage app → ⋮ → Reboot app**.")
        return

    with st.expander("➕ Add Task", expanded=not db.get_work_tasks()):
        with st.form("add_work_task"):
            w1, w2 = st.columns([3, 1])
            with w1:
                wtitle = st.text_input("Task *", placeholder="e.g. Update client holdings")
            with w2:
                wfreq = st.selectbox("Frequency", ["daily", "weekly", "monthly"],
                                     format_func=lambda f: WORK_LABEL[f])
            wnotes = st.text_input("Notes", placeholder="Optional detail")
            if st.form_submit_button("Add Task", type="primary"):
                if not wtitle.strip():
                    st.error("Task description is required.")
                else:
                    db.add_work_task(wtitle.strip(), wfreq, wnotes.strip())
                    st.success(f"Added: {wtitle.strip()}")
                    st.rerun()

    status = get_work_status()
    if not status["tasks"]:
        st.info("No tasks yet — add your first one above.")
        return

    p1, p2, p3 = st.columns(3)
    with p1:
        metric_card("Pending Now", str(len(status["pending"])),
                    "loss" if status["pending"] else "profit")
    with p2:
        metric_card("Completed", str(len(status["done"])), "profit")
    with p3:
        metric_card("Total Tasks", str(len(status["tasks"])))

    st.markdown("---")
    render_work_banner()

    done_ids = {t["id"] for t in status["done"]}
    for freq in ("daily", "weekly", "monthly"):
        rows = [t for t in status["tasks"] if t["frequency"] == freq]
        if not rows:
            continue
        st.subheader(f"{WORK_ICON[freq]} {WORK_LABEL[freq]}")
        st.caption(f"Current period: **{period_label(freq)}**")
        pk = period_key(freq)

        for t in rows:
            is_done = t["id"] in done_ids
            c1, c2, c3 = st.columns([6, 2, 1])
            with c1:
                mark = "✅" if is_done else "⬜"
                colour = "#8899a6" if is_done else "#dbe4ee"
                deco = "line-through" if is_done else "none"
                note = (f"<div style='font-size:11.5px;color:#6b7785;margin-left:24px;'>"
                        f"{t['notes']}</div>" if t.get("notes") else "")
                st.markdown(
                    f"<div style='padding:4px 0;'><span style='font-size:15px;'>{mark}</span> "
                    f"<span style='color:{colour};text-decoration:{deco};"
                    f"font-size:14px;'>{t['title']}</span>{note}</div>",
                    unsafe_allow_html=True)
            with c2:
                last = db.get_last_done(t["id"])
                st.markdown(
                    f"<div style='font-size:11.5px;color:#6b7785;padding-top:8px;'>"
                    f"{'Last: ' + last if last else 'Never completed'}</div>",
                    unsafe_allow_html=True)
            with c3:
                if is_done:
                    if st.button("Undo", key=f"wk_undo_{t['id']}", use_container_width=True):
                        db.unmark_work_done(t["id"], pk)
                        st.rerun()
                else:
                    if st.button("Done", key=f"wk_done_{t['id']}", type="primary",
                                 use_container_width=True):
                        db.mark_work_done(t["id"], pk)
                        st.rerun()
        st.markdown("")

    with st.expander("⚙️ Manage Tasks"):
        opts = {f"{WORK_LABEL[t['frequency']]} · {t['title']}": t["id"]
                for t in status["tasks"]}
        sel = st.selectbox("Task", list(opts.keys()), key="wk_manage_sel")
        tid = opts[sel]
        cur_t = next(t for t in status["tasks"] if t["id"] == tid)
        e1, e2 = st.columns([3, 1])
        with e1:
            new_title = st.text_input("Title", value=cur_t["title"], key=f"wk_t_{tid}")
        with e2:
            new_freq = st.selectbox(
                "Frequency", ["daily", "weekly", "monthly"],
                index=["daily", "weekly", "monthly"].index(cur_t["frequency"]),
                format_func=lambda f: WORK_LABEL[f], key=f"wk_f_{tid}")
        new_notes = st.text_input("Notes", value=cur_t.get("notes") or "", key=f"wk_n_{tid}")
        b1, b2 = st.columns(2)
        if b1.button("💾 Save", key=f"wk_save_{tid}", use_container_width=True):
            db.update_work_task(tid, title=new_title.strip(),
                                frequency=new_freq, notes=new_notes.strip())
            st.success("Saved.")
            st.rerun()
        if b2.button("🗑️ Delete task", key=f"wk_del_{tid}", use_container_width=True,
                     help="Removes the task and its completion history"):
            db.delete_work_task(tid)
            st.success("Deleted.")
            st.rerun()

    with st.expander("🕘 Completion History"):
        hist = db.get_work_history(200)
        if not hist:
            st.info("Nothing completed yet.")
        else:
            hdf = pd.DataFrame([{
                "Task": h["title"],
                "Frequency": WORK_LABEL.get(h["frequency"], h["frequency"]),
                "Period": h["period_key"],
                "Completed At": str(h["done_at"])[:19],
                "Notes": h.get("notes") or "",
            } for h in hist])
            st.dataframe(hdf, width="stretch", hide_index=True,
                         height=min(420, 50 + 35 * len(hdf)))
            st.download_button("⬇️ Download History (CSV)",
                               data=hdf.to_csv(index=False).encode("utf-8"),
                               file_name=f"work_history_{datetime.now():%Y%m%d}.csv",
                               mime="text/csv", key="wk_hist_dl")



# ── Sidebar ─────────────────────────────────────────────────────────────────

st.sidebar.markdown("""
<div style="text-align:center; padding: 10px 0 5px;">
    <span style="font-size: 36px;">🙏</span>
    <h2 style="margin: 5px 0 0; color: #d4af37 !important; font-size: 22px;
               text-shadow: 0 0 20px rgba(212,175,55,0.2);">
        Smallcase Manager
    </h2>
    <p style="color: rgba(212,175,55,0.5); font-size: 11px; margin: 2px 0 0;
              letter-spacing: 2px;">
        कर्मण्येवाधिकारस्ते
    </p>
</div>
""", unsafe_allow_html=True)

# Create new smallcase
with st.sidebar.expander("➕ Create New Smallcase", expanded=False):
    with st.form("new_sc_form"):
        sc_name = st.text_input("Smallcase Name")
        sc_desc = st.text_input("Description")
        sc_group = st.text_input("Group (e.g. Smallcase / App / R Wadiwala)",
                                  help="Group multiple folios together on the Master Dashboard")
        sc_amount = st.number_input("Total Investable Amount (₹)", min_value=0.0,
                                    value=100000.0, step=10000.0)
        sc_design = st.checkbox("Design Mode (Simulation)", value=False)
        submitted = st.form_submit_button("Create")
        if submitted and sc_name:
            try:
                db.create_smallcase(sc_name, sc_desc, sc_amount, sc_design)
                # Save group name immediately after creation
                new_sc_list = db.get_all_smallcases()
                for s in new_sc_list:
                    if s["name"] == sc_name:
                        db.update_smallcase(s["id"], group_name=sc_group.strip())
                        break
                st.success(f"Created: {sc_name}")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

# List all smallcases
all_sc = db.get_all_smallcases()
sc_names = [s["name"] for s in all_sc]

if not all_sc:
    st.sidebar.info("No smallcases yet. Create one above.")

# ── Grouped Sidebar Navigation ──────────────────────────────────────────────
st.sidebar.markdown("---")

# Session-state based navigation (replaces radio widget)
if "nav" not in st.session_state:
    st.session_state["nav"] = "🏠 Master Dashboard"

def _nav_btn(label: str, key: str, container=None, tooltip: str | None = None,
             nav_value: str | None = None):
    """Render a nav button. Active item uses type='primary' so the CSS above
    can style it with a gold left rail.

    `nav_value` keeps the routing key stable when the label carries something
    volatile (e.g. a pending-task count), which would otherwise break both the
    active highlight and the router as the number changes.
    """
    target = container if container is not None else st.sidebar
    value = nav_value or label
    is_active = st.session_state["nav"] == value
    if target.button(
        label, key=key, use_container_width=True,
        type="primary" if is_active else "secondary",
        help=tooltip,
    ):
        st.session_state["nav"] = value
        st.rerun()


# Master Dashboard — always at top
_nav_btn("🏠 Master Dashboard", "nav_master")
# Mutual Funds — always visible as second item
_nav_btn("📊 Mutual Funds", "nav_mf")
# News across every folio's holdings
_nav_btn("📰 News", "nav_news")
# Advisory clients — mandates, deployment and valuation
_nav_btn("👥 Clients", "nav_clients")
# Weekly subscriber update — this week's changes + rationale
_nav_btn("📣 Weekly Update", "nav_weekly")

# Work tracker — label carries the pending count so it's visible on every page
_work_pending = work_pending_count()
_nav_btn(f"✅ Work Tracker{f'  ·  {_work_pending}' if _work_pending else ''}",
         "nav_work", nav_value="✅ Work Tracker",
         tooltip=(f"{_work_pending} task(s) pending" if _work_pending
                  else "All work up to date"))

# Group folios by group_name
_groups: dict[str, list] = {}
_ungrouped: list = []
for _sc in all_sc:
    _grp = (_sc.get("group_name") or "").strip()
    _label = f"{'🧪' if _sc['is_design_mode'] else '📁'} {_sc['name']}"
    if _grp:
        _groups.setdefault(_grp, []).append((_label, _sc))
    else:
        _ungrouped.append((_label, _sc))

# Render each group as a collapsible section, with a count badge so you can see
# how many folios a collapsed group holds without opening it.
for _grp_name, _folios in sorted(_groups.items()):
    _active_in_group = any(st.session_state["nav"] == lbl for lbl, _ in _folios)
    _hdr = f"{_grp_name}  ·  {len(_folios)}"
    with st.sidebar.expander(_hdr, expanded=_active_in_group):
        for _lbl, _sc in _folios:
            _nav_btn(_lbl, f"nav_{_sc['id']}", container=st,
                     tooltip=_sc["name"])

# Ungrouped folios (no group assigned yet) — show flat below groups
if _ungrouped:
    st.sidebar.markdown(
        "<div style='font-size:11px;font-weight:700;letter-spacing:1.1px;"
        "text-transform:uppercase;color:#8a97a8;padding:6px 6px 2px;'>Ungrouped</div>",
        unsafe_allow_html=True,
    )
    for _lbl, _sc in _ungrouped:
        _nav_btn(_lbl, f"nav_{_sc['id']}", tooltip=_sc["name"])

nav = st.session_state["nav"]


# ── Master Dashboard ───────────────────────────────────────────────────────

def render_master_dashboard():
    st.title("Master Smallcase Dashboard")
    st.caption(f"Last refreshed: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")

    # Outstanding work first — this is the landing page, so it must be seen
    render_work_banner()

    if not all_sc:
        st.info("Create your first smallcase from the sidebar to get started.")
        return

    # ── Master Search ────────────────────────────────────────────────────────
    st.subheader("🔍 Master Search")
    search_query = st.text_input(
        "Search any stock across all folios",
        placeholder="Type stock name or ticker e.g. SBILIFE, Infosys...",
        key="master_search_input",
    )
    if search_query and len(search_query) >= 2:
        try:
            results = db.search_holdings(search_query)
        except Exception as _se:
            st.error(f"Search error: {_se}")
            results = []
        if results:
            live_tickers = list({r["ticker"] for r in results})
            live_data = fin.fetch_live_data(live_tickers)
            sr_rows = []
            for r in results:
                ld = live_data.get(r["ticker"], fin._empty_quote())
                cp = ld["current_price"] if ld["current_price"] > 0 else r["buy_price"]
                invested = round(r["units"] * r["buy_price"], 2)
                mkt_val  = round(r["units"] * cp, 2)
                pnl      = round(mkt_val - invested, 2)
                sr_rows.append({
                    "Group":      r["group_name"] or "—",
                    "Folio":      r["sc_name"],
                    "Stock":      r["scrip_name"],
                    "Ticker":     r["ticker"],
                    "Wt %":       r["weightage"],
                    "Units":      round(r["units"], 2),
                    "Buy Price":  r["buy_price"],
                    "Cur Price":  cp,
                    "Invested":   invested,
                    "Mkt Value":  mkt_val,
                    "P/L":        pnl,
                    "P/L %":      round(pnl / invested * 100, 2) if invested > 0 else 0,
                })
            sr_df = pd.DataFrame(sr_rows)
            st.success(f"Found **{len(sr_df)}** position(s) matching **'{search_query}'**")
            st.dataframe(
                sr_df.style
                    .map(color_pnl, subset=["P/L", "P/L %"])
                    .format({
                        "Wt %":      "{:.1f}%",
                        "Units":     "{:.2f}",
                        "Buy Price": "₹{:,.2f}",
                        "Cur Price": "₹{:,.2f}",
                        "Invested":  "₹{:,.0f}",
                        "Mkt Value": "₹{:,.0f}",
                        "P/L":       "₹{:,.0f}",
                        "P/L %":     "{:.2f}%",
                    }),
                width="stretch", hide_index=True,
            )
        else:
            st.warning(f"No active holdings found matching '{search_query}'")

    st.markdown("---")

    # Aggregate data across all live (non-design) smallcases
    total_invested = 0
    total_market_val = 0
    total_unrealized = 0
    total_realized = 0
    sector_data = {}
    sc_summaries = []   # flat list for all smallcases
    group_totals = {}   # group_name → aggregated metrics

    for sc in all_sc:
        if sc["is_design_mode"]:
            continue
        realized = db.get_realized_pnl(sc["id"])["total_realized"]
        holdings = db.get_holdings(sc["id"])

        if not holdings.empty:
            table = build_holdings_table(holdings, sc["total_investable_amount"])
        else:
            table = pd.DataFrame()

        if not table.empty:
            inv = table["Invested Amount"].sum()
            mv  = table["Market Value"].sum()
            pl  = table["P/L"].sum()
        else:
            inv = mv = pl = 0

        if inv == 0 and realized == 0:
            continue

        total_invested    += inv
        total_market_val  += mv
        total_unrealized  += pl
        total_realized    += realized

        if not table.empty:
            for _, row in table.iterrows():
                ind = row["Industry"] if row["Industry"] else "Unknown"
                sector_data[ind] = sector_data.get(ind, 0) + row["Market Value"]

        combined_pl = pl + realized
        grp = sc.get("group_name") or "Ungrouped"
        sc_summaries.append({
            "Group":        grp,
            "Folio":        sc["name"],
            "Invested":     inv,
            "Market Value": mv,
            "Unrealized P/L": pl,
            "Realized P/L": realized,
            "Total P/L":    combined_pl,
            "Total P/L %":  round(combined_pl / inv * 100, 2) if inv > 0 else 0,
            "Stocks":       len(table) if not table.empty else 0,
        })

        # Group-level rollup
        if grp not in group_totals:
            group_totals[grp] = {"inv": 0, "mv": 0, "unreal": 0, "real": 0}
        group_totals[grp]["inv"]    += inv
        group_totals[grp]["mv"]     += mv
        group_totals[grp]["unreal"] += pl
        group_totals[grp]["real"]   += realized

    # ── Top-level metric cards ────────────────────────────────────────────────
    total_pnl = total_unrealized + total_realized
    pnl_pct   = round(total_pnl / total_invested * 100, 2) if total_invested > 0 else 0
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1: metric_card("Total Invested",   format_inr(total_invested))
    with col2: metric_card("Current Value",    format_inr(total_market_val),
                            "profit" if total_market_val >= total_invested else "loss")
    with col3: metric_card("Unrealized P/L",   format_inr(total_unrealized),
                            "profit" if total_unrealized >= 0 else "loss")
    with col4: metric_card("Realized P/L",     format_inr(total_realized),
                            "profit" if total_realized >= 0 else "loss")
    with col5: metric_card("Total P/L",
                            f"{format_inr(total_pnl)} ({pnl_pct}%)",
                            "profit" if total_pnl >= 0 else "loss")

    st.markdown("---")

    # ── Group & Folio breakdown ───────────────────────────────────────────────
    if sc_summaries:
        st.subheader("Portfolio Breakdown by Group")

        groups_sorted = sorted(group_totals.keys())
        for grp in groups_sorted:
            gt = group_totals[grp]
            g_total_pl = gt["unreal"] + gt["real"]
            g_pl_pct   = round(g_total_pl / gt["inv"] * 100, 2) if gt["inv"] > 0 else 0
            color_cls  = "profit" if g_total_pl >= 0 else "loss"

            # Group header with summary
            with st.expander(
                f"**{grp}**  ·  Invested {format_inr(gt['inv'])}  ·  "
                f"MktVal {format_inr(gt['mv'])}  ·  "
                f"Total P/L {format_inr(g_total_pl)} ({g_pl_pct}%)",
                expanded=True,
            ):
                grp_folios = [s for s in sc_summaries if s["Group"] == grp]
                grp_df = pd.DataFrame(grp_folios).drop(columns=["Group"])
                st.dataframe(
                    grp_df.style
                        .map(color_pnl, subset=["Unrealized P/L", "Realized P/L",
                                                "Total P/L", "Total P/L %"])
                        .format({
                            "Invested":       "₹{:,.0f}",
                            "Market Value":   "₹{:,.0f}",
                            "Unrealized P/L": "₹{:,.0f}",
                            "Realized P/L":   "₹{:,.0f}",
                            "Total P/L":      "₹{:,.0f}",
                            "Total P/L %":    "{:.2f}%",
                        }),
                    width="stretch", hide_index=True,
                )

        st.markdown("---")

        col_left, col_right = st.columns([3, 2])
        with col_left:
            st.subheader("All Folios — Combined View")
            all_df = pd.DataFrame(sc_summaries)
            st.dataframe(
                all_df.style
                    .map(color_pnl, subset=["Unrealized P/L", "Realized P/L",
                                            "Total P/L", "Total P/L %"])
                    .format({
                        "Invested":       "₹{:,.0f}",
                        "Market Value":   "₹{:,.0f}",
                        "Unrealized P/L": "₹{:,.0f}",
                        "Realized P/L":   "₹{:,.0f}",
                        "Total P/L":      "₹{:,.0f}",
                        "Total P/L %":    "{:.2f}%",
                    }),
                width="stretch", hide_index=True,
            )

        with col_right:
            st.subheader("Sector Exposure")
            if sector_data:
                fig = px.pie(
                    names=list(sector_data.keys()),
                    values=list(sector_data.values()),
                    hole=0.45,
                    color_discrete_sequence=px.colors.qualitative.Set3,
                )
                fig.update_traces(textposition='inside', textinfo='percent',
                                  hoverinfo='label+percent+value')
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#e0e0e0", height=450,
                    margin=dict(t=20, b=20, l=20, r=20),
                    showlegend=True,
                    legend=dict(font=dict(size=9), orientation="h",
                                yanchor="top", y=-0.1, xanchor="center", x=0.5),
                )
                st.plotly_chart(fig, use_container_width=True)

    # Capital allocation bar chart
    if sc_summaries:
        st.subheader("Capital Allocation by Folio")
        alloc_df = pd.DataFrame(sc_summaries)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=alloc_df["Folio"], y=alloc_df["Invested"],
                             name="Invested",     marker_color="#5c6bc0"))
        fig.add_trace(go.Bar(x=alloc_df["Folio"], y=alloc_df["Market Value"],
                             name="Market Value", marker_color="#26a69a"))
        fig.update_layout(
            barmode="group",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e0e0e0", height=350,
            margin=dict(t=20, b=40),
            xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#2d2d44"),
        )
        st.plotly_chart(fig, width="stretch")


# ── R Wadiwala Transaction Statement helpers ───────────────────────────────

def _parse_rw_xls(file_bytes: bytes):
    """
    Parse R Wadiwala transaction statement.
    Supports HTML-disguised .xls and real .xlsx files.
    Uses only stdlib html.parser + openpyxl (already a dependency) — no lxml/html5lib needed.
    Returns (scheme_name: str, holdings: list[dict], date_range: str).
    holdings dicts have keys: scrip_name, group, net_qty, avg_cost, invested.
    """
    import io as _io, re as _re
    from html.parser import HTMLParser

    class _TableParser(HTMLParser):
        """Extract all HTML tables using Python stdlib — zero external deps."""
        def __init__(self):
            super().__init__()
            self.tables: list = []
            self._table: list = []
            self._row: list = []
            self._cell: list = []
            self._in_cell = False

        def handle_starttag(self, tag, attrs):
            if tag == 'table':
                self._table = []
            elif tag == 'tr':
                self._row = []
            elif tag in ('td', 'th'):
                self._cell = []
                self._in_cell = True

        def handle_endtag(self, tag):
            if tag in ('td', 'th'):
                self._row.append(''.join(self._cell).strip())
                self._in_cell = False
            elif tag == 'tr' and self._row:
                self._table.append(self._row[:])
                self._row = []
            elif tag == 'table' and self._table:
                self.tables.append(self._table[:])
                self._table = []

        def handle_data(self, data):
            if self._in_cell:
                self._cell.append(data)

    df = None

    # Strategy 1 — HTML-formatted XLS (stdlib html.parser, no external deps)
    try:
        text = file_bytes.decode('utf-8', errors='replace')
        parser = _TableParser()
        parser.feed(text)
        if parser.tables:
            raw = parser.tables[0]
            max_cols = max((len(r) for r in raw), default=0)
            padded = [r + [''] * (max_cols - len(r)) for r in raw]
            df = pd.DataFrame(padded)
    except Exception:
        pass

    # Strategy 2 — Real Excel file (.xlsx via openpyxl, already in requirements)
    if df is None:
        try:
            df = pd.read_excel(_io.BytesIO(file_bytes), header=None, engine='openpyxl')
        except Exception:
            pass

    if df is None or df.empty:
        raise ValueError(
            "Could not parse the file. Tried HTML and Excel formats. "
            "Make sure it is the R Wadiwala Transaction Statement (.xls or .xlsx)."
        )

    # Extract scheme name and date range from header row
    header_text = str(df.iloc[0, 0])
    scheme_name = ""
    date_range = ""

    sm = _re.search(r'Scheme:\s*(.+?)\s*As On Date', header_text)
    if sm:
        parts = [p.strip() for p in sm.group(1).split('-') if p.strip()]
        non_meta = [p for p in parts if p.lower() not in ('advisory', 'research', 'research anlaytics')]
        scheme_name = non_meta[-1] if non_meta else sm.group(1).strip()

    dm = _re.search(r'As On Date:?\s*(\S+)\s*[-–]\s*(\S+)', header_text)
    if dm:
        date_range = f"{dm.group(1)} to {dm.group(2)}"

    def _num(v):
        """Parse a numeric cell that may carry thousands separators, currency
        symbols or parenthesised negatives. Statements format amounts over 999
        as '1,234.56', which a bare float() would reject."""
        if v is None:
            return None
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        s = str(v).strip()
        if not s or s.lower() in ('nan', 'none', '-'):
            return None
        neg = s.startswith('(') and s.endswith(')')
        if neg:
            s = s[1:-1]
        s = (s.replace(',', '').replace('₹', '')
              .replace('Rs.', '').replace('Rs', '').strip())
        try:
            f = float(s)
        except ValueError:
            return None
        return -f if neg else f

    # Locate columns by their HEADING, not position. R Wadiwala has changed the
    # layout before (Service Charge / STT / Other Charges were inserted before
    # Net Amount, which silently turned every buy cost into 0 when columns
    # were read by position).
    col = {'date': 1, 'type': 2, 'qty': 3, 'rate': 4, 'amount': 5}   # legacy layout
    for _, hrow in df.head(10).iterrows():
        cells = [_re.sub(r'[^a-z]', '', str(c).lower()) for c in hrow.tolist()]
        if 'scripname' in cells and 'quantity' in cells:
            def _find(*names):
                for n in names:
                    if n in cells:
                        return cells.index(n)
                return None
            found = {
                'date': _find('transactiondate', 'tradedate', 'date'),
                'type': _find('buysell', 'transactiontype', 'type'),
                'qty': _find('quantity', 'qty'),
                'rate': _find('netrate', 'rate', 'price'),
                'amount': _find('netamount', 'amount', 'value'),
            }
            col.update({k: v for k, v in found.items() if v is not None})
            break
    ci = col

    # Parse transaction rows
    data_rows, current_group = [], None
    skipped_rows = []
    for _, row in df.iterrows():
        val = str(row[0]).strip()
        if val.startswith('Group:'):
            current_group = val.replace('Group:', '').strip()
        elif val in ('Group Total', 'Grand Total') or 'Client:' in val or val == 'Scrip Name':
            continue
        elif pd.notna(row[ci['date']]) and \
                str(row[ci['date']]).strip() not in ('Transaction Date', 'NaN', 'nan', ''):
            qty, rate, amount = _num(row[ci['qty']]), _num(row[ci['rate']]), _num(row[ci['amount']])
            if qty is None or amount is None:
                # Never drop silently — a discarded row corrupts the holdings.
                skipped_rows.append(f"{val} | {row[ci['date']]} | qty={row[ci['qty']]!r} "
                                    f"amt={row[ci['amount']]!r}")
                continue
            data_rows.append({
                'group': current_group,
                'scrip': val,
                'date': str(row[ci['date']]).strip(),
                'type': str(row[ci['type']]).strip(),
                'qty': qty,
                'rate': rate if rate is not None else 0.0,
                'amount': amount,
            })

    if not data_rows:
        raise ValueError("No transaction rows found in the file. Is this the correct format?")

    # Process ALL groups (Equity + Mutual Fund + any others)
    # so the total invested matches the full capital deployed
    hmap: dict = {}
    hmap_group: dict = {}
    for r in data_rows:
        s = r['scrip']
        if s not in hmap:
            hmap[s] = {'buy_qty': 0.0, 'buy_amt': 0.0, 'sell_qty': 0.0}
            hmap_group[s] = r.get('group') or ''
        kind = r['type'].strip().lower()
        if kind in ('buy', 'b', 'purchase'):
            hmap[s]['buy_qty'] += r['qty']
            hmap[s]['buy_amt'] += abs(r['amount'])
        elif kind in ('sale', 'sell', 's'):
            hmap[s]['sell_qty'] += r['qty']

    holdings = []
    for scrip, h in sorted(hmap.items()):
        net_qty = round(h['buy_qty'] - h['sell_qty'], 4)
        avg_cost = round(h['buy_amt'] / h['buy_qty'], 4) if h['buy_qty'] > 0 else 0.0
        holdings.append({
            'scrip_name': scrip,
            'group': hmap_group.get(scrip, ''),
            'buy_qty': h['buy_qty'],
            'sell_qty': h['sell_qty'],
            'net_qty': net_qty,
            'avg_cost': avg_cost,
            'invested': round(avg_cost * net_qty, 2) if net_qty > 0 else 0.0,
        })

    meta = {
        'txn_count': len(data_rows),
        'skipped_rows': skipped_rows,
    }
    return scheme_name, holdings, date_range, meta


STAR_LABELS = {3: "3 ★★★", 5: "5 ★★★★★", 7: "7 ★★★★★★★"}
STAR_FROM_LABEL = {v: k for k, v in STAR_LABELS.items()}


def _render_call_book(sc: dict, sc_id: int, table: pd.DataFrame):
    """Call type, star rating (confidence) and live Buy/Hold/Sell per call."""
    with st.container(border=True):
        calls = table[table["Ticker"].str.upper() != db.RESIDUAL_TICKER].copy()
        if calls.empty:
            st.info("No calls in this folio yet.")
            return

        n = lambda col, val: int((calls[col] == val).sum())
        unrated = int(((calls["Stars"] == 0) | (calls["Type"] == "")).sum())
        c = st.columns(7)
        with c[0]:
            metric_card("Buy", str(n("Status", "BUY")), "profit")
        with c[1]:
            metric_card("Hold", str(n("Status", "HOLD")), "neutral")
        with c[2]:
            metric_card("Partial Booked", str(n("Status", db.PARTIAL_PB)), "neutral")
        with c[3]:
            metric_card("Sell", str(n("Status", "SELL")), "loss" if n("Status", "SELL") else "neutral")
        with c[4]:
            metric_card("Investment", str(n("Type", "Investment")))
        with c[5]:
            metric_card("Trading", str(n("Type", "Trading")))
        with c[6]:
            metric_card("Needs Rating", str(unrated), "loss" if unrated else "profit")

        f1, f2, _ = st.columns([1, 1, 2])
        with f1:
            ftype = st.selectbox("Type", ["All", "Investment", "Trading", "Not set"],
                                 key=f"cb_ft_{sc_id}")
        with f2:
            fstat = st.selectbox("Call", ["All"] + list(db.CALL_STATUSES), key=f"cb_fs_{sc_id}")
        view = calls
        if ftype == "Not set":
            view = view[view["Type"] == ""]
        elif ftype != "All":
            view = view[view["Type"] == ftype]
        if fstat != "All":
            view = view[view["Status"] == fstat]

        if view.empty:
            st.info("No calls match this filter.")
            return

        ed = pd.DataFrame({
            "ID": view["ID"].astype(int).values,
            "Stock": view["Scrip Name"].values,
            "Type": [t if t in db.CALL_TYPES else None for t in view["Type"]],
            "Rating": [STAR_LABELS.get(int(s)) for s in view["Stars"]],
            "Call": [s if s in db.CALL_STATUSES else "BUY" for s in view["Status"]],
            "Target ₹": view["Target"].astype(float).values,
            "CMP": view["Current Price"].astype(float).values,
            "P/L %": view["P/L %"].astype(float).values,
            "Weight %": view["Weightage %"].astype(float).values,
            "Note": [""] * len(view),
        })
        st.caption("Change **Type**, **Rating**, **Call** or **Target** and add a short "
                   "**Note** explaining why — changes are dated and flow into the "
                   "Weekly Update. Reduce Position sets the call to *Partial Profit "
                   "Booking* and Exit Position sets it to *Sell* automatically.")
        edited = st.data_editor(
            ed, hide_index=True, width="stretch", num_rows="fixed",
            key=f"cb_ed_{sc_id}_{ftype}_{fstat}",
            column_config={
                "ID": None,
                "Stock": st.column_config.TextColumn(disabled=True, width="medium"),
                "Type": st.column_config.SelectboxColumn(
                    "Type", options=list(db.CALL_TYPES), width="small"),
                "Rating": st.column_config.SelectboxColumn(
                    "Rating", options=list(STAR_LABELS.values()), width="small",
                    help="Confidence: 3, 5 or 7 stars"),
                "Call": st.column_config.SelectboxColumn(
                    "Call", options=list(db.CALL_STATUSES), width="medium", required=True),
                "Target ₹": st.column_config.NumberColumn(
                    "Target ₹ ✏️", min_value=0.0, step=0.5, format="₹%.2f",
                    help="Target price for this call (0 = none). Revisions are logged."),
                "CMP": st.column_config.NumberColumn(disabled=True, format="₹%.2f"),
                "P/L %": st.column_config.NumberColumn(disabled=True, format="%.2f%%"),
                "Weight %": st.column_config.NumberColumn(disabled=True, format="%.1f%%"),
                "Note": st.column_config.TextColumn(
                    "Note (why) ✏️", width="large",
                    help="Optional — the reason for this change"),
            },
        )

        def _nv(v):
            """Blank-ish editor value → None (editor may return None, NaN or '')."""
            if v is None or (isinstance(v, float) and pd.isna(v)):
                return None
            v = str(v).strip()
            return v or None

        orig = ed.set_index("ID")
        pending = []
        for _, r in edited.iterrows():
            o = orig.loc[int(r["ID"])]
            ch = {}
            if _nv(r["Type"]) != _nv(o["Type"]):
                ch["call_type"] = _nv(r["Type"]) or ""
            if _nv(r["Rating"]) != _nv(o["Rating"]):
                ch["star_rating"] = STAR_FROM_LABEL.get(_nv(r["Rating"]), 0)
            if _nv(r["Call"]) and _nv(r["Call"]) != _nv(o["Call"]):
                ch["call_status"] = _nv(r["Call"])
            new_tg = r["Target ₹"]
            new_tg = 0.0 if new_tg is None or pd.isna(new_tg) else round(float(new_tg), 2)
            if abs(new_tg - float(o["Target ₹"] or 0)) > 0.004:
                ch["target_price"] = new_tg
            if ch:
                pending.append((int(r["ID"]), ch, _nv(r["Note"]) or ""))

        s1, s2 = st.columns([1, 3])
        with s1:
            if st.button(f"💾 Save changes{f' ({len(pending)})' if pending else ''}",
                         key=f"cb_save_{sc_id}", type="primary", disabled=not pending):
                today = date.today().strftime("%Y-%m-%d")
                for hid, ch, note in pending:
                    db.update_call(hid, sc_id, ch, today, note)
                st.success(f"Updated {len(pending)} call(s).")
                st.rerun()

        sells = calls[calls["Status"] == "SELL"]
        if not sells.empty:
            st.warning(
                "🔴 Marked **SELL** but still held: "
                + ", ".join(sells["Scrip Name"].head(8).tolist())
                + ". Close them with **🚪 Exit Position** once the exit is done "
                  "so realized P/L is booked.")

        with st.expander("🕘 Call history"):
            opts = {f"{r['Scrip Name']} ({r['Ticker']})": int(r["ID"])
                    for _, r in calls.iterrows()}
            pick = st.selectbox("Call", list(opts.keys()), key=f"cb_hist_{sc_id}")
            hist = db.get_call_history(opts[pick])
            if hist.empty:
                st.caption("No changes recorded for this call yet.")
            else:
                label = {"call_status": "Call", "star_rating": "Rating", "call_type": "Type",
                         "target_price": "Target", "stop_loss": "Stop-loss",
                         "weightage": "Weight"}
                st.dataframe(pd.DataFrame({
                    "Date": hist["changed_on"].astype(str).str[:10],
                    "Changed": hist["field"].map(label).fillna(hist["field"]),
                    "From": hist["old_value"].replace("", "—"),
                    "To": hist["new_value"].replace("", "—"),
                    "Why": hist["rationale"],
                }), width="stretch", hide_index=True)


def _render_rw_import(sc: dict, sc_id: int, total_amount: float):
    """Render the R Wadiwala transaction statement import panel."""
    with st.container(border=True):
        st.markdown(
            "Upload the **Transaction Statement (.xls)** received from R Wadiwala. "
            "The system will calculate current holdings (net quantity & weighted avg cost) "
            "from all Buy/Sell transactions and **replace** existing holdings in this folio."
        )
        st.warning(
            "⚠️ Importing will **delete all existing active holdings** in this folio "
            "and replace them with calculated data from the statement."
        )

        uploaded = st.file_uploader(
            "Upload R Wadiwala Transaction Statement (.xls)",
            type=["xls", "xlsx", "html"],
            key=f"rw_upload_{sc_id}",
        )

        if not uploaded:
            return

        try:
            raw_bytes = uploaded.read()
            scheme_name, holdings_raw, date_range, parse_meta = _parse_rw_xls(raw_bytes)

            if not holdings_raw:
                st.error("No holdings found in the statement.")
                return

            # Surface any rows we could not read — silently dropping them would
            # corrupt the computed holdings.
            bad_rows = parse_meta.get('skipped_rows') or []
            if bad_rows:
                st.error(
                    f"⚠️ {len(bad_rows)} transaction row(s) could not be read and were "
                    "excluded. The holdings below may be incomplete."
                )
                with st.expander("Show unreadable rows"):
                    st.code("\n".join(bad_rows), language="text")

            # Build scrip→ticker map from existing holdings in this folio
            existing_h = db.get_holdings(sc_id, active_only=False)
            scrip_to_ticker: dict[str, str] = {}
            if not existing_h.empty:
                for _, row in existing_h.iterrows():
                    sn = (row.get('scrip_name') or '').strip().upper()
                    tk = (row.get('ticker') or '').strip()
                    if sn and tk:
                        scrip_to_ticker[sn] = tk

            # Build editable table
            edit_rows = []
            for h in holdings_raw:
                ticker_guess = scrip_to_ticker.get(h['scrip_name'].upper(), '')
                edit_rows.append({
                    'Include': h['net_qty'] > 0,
                    'Group': h.get('group', ''),
                    'Scrip Name': h['scrip_name'],
                    'NSE Ticker': ticker_guess,
                    'Bought': h.get('buy_qty', 0),
                    'Sold': h.get('sell_qty', 0),
                    'Net Qty': h['net_qty'],
                    'Avg Cost (₹)': h['avg_cost'],
                    'Invested (₹)': h['invested'],
                })

            edit_df = pd.DataFrame(edit_rows)

            active_count = sum(1 for r in edit_rows if r['Net Qty'] > 0)
            exited_count = sum(1 for r in edit_rows if r['Net Qty'] == 0)
            negative_rows = [r for r in edit_rows if r['Net Qty'] < 0]
            total_all = sum(r['Invested (₹)'] for r in edit_rows if r['Net Qty'] > 0)

            st.markdown(
                f"**Scheme:** {scheme_name} | **Period:** {date_range} | "
                f"**{parse_meta.get('txn_count', 0)}** transactions read | "
                f"**{active_count}** open, **{exited_count}** fully exited | "
                f"**Total invested: ₹{total_all:,.2f}**"
            )

            if negative_rows:
                names = ", ".join(r['Scrip Name'] for r in negative_rows)
                st.warning(
                    f"⚠️ **{len(negative_rows)} holding(s) sold more than bought within this "
                    f"statement period**: {names}.\n\n"
                    "This means shares were purchased **before** the statement's start date, "
                    "so this file alone cannot determine their true cost. They are excluded "
                    "by default. To capture them, re-download the statement with a start date "
                    "covering the original purchase."
                )

            st.caption(
                "Only holdings with **Net Qty > 0** are ticked — these are your current "
                "positions. Fill in the **NSE Ticker** for each; stocks already in this folio "
                "are auto-filled. Untick anything you want to skip (e.g. the liquid sweep fund)."
            )

            edited = st.data_editor(
                edit_df,
                column_config={
                    'Include': st.column_config.CheckboxColumn('Include', width='small'),
                    'Group': st.column_config.TextColumn('Group', disabled=True, width='small'),
                    'Scrip Name': st.column_config.TextColumn('Scrip Name', disabled=True, width='large'),
                    'NSE Ticker': st.column_config.TextColumn(
                        'NSE Ticker', width='medium',
                        help="NSE ticker symbol without .NS suffix (e.g., MANINDS, HFCL, SCI)."
                    ),
                    'Bought': st.column_config.NumberColumn('Bought', disabled=True, format='%.0f', width='small'),
                    'Sold': st.column_config.NumberColumn('Sold', disabled=True, format='%.0f', width='small'),
                    'Net Qty': st.column_config.NumberColumn('Net Qty', disabled=True, format='%.0f', width='small'),
                    'Avg Cost (₹)': st.column_config.NumberColumn('Avg Cost (₹)', disabled=True, format='%.2f'),
                    'Invested (₹)': st.column_config.NumberColumn('Invested (₹)', disabled=True, format='%.2f'),
                },
                use_container_width=True,
                hide_index=True,
                key=f"rw_edit_{sc_id}",
                num_rows='fixed',
            )

            to_import = edited[edited['Include'] & (edited['Net Qty'] > 0)].copy()
            missing_tickers = to_import[to_import['NSE Ticker'].str.strip() == '']

            if not missing_tickers.empty:
                st.warning(
                    f"⚠️ {len(missing_tickers)} stock(s) need an NSE Ticker before importing: "
                    + ', '.join(missing_tickers['Scrip Name'].tolist())
                )

            total_invested = float(to_import['Invested (₹)'].sum())

            # A zero buy price means the amounts weren't read — importing would
            # wipe the folio's Invested figure. Refuse rather than save it.
            zero_cost = to_import[to_import['Avg Cost (₹)'] <= 0]
            if not zero_cost.empty:
                st.error(
                    f"⛔ {len(zero_cost)} holding(s) came out with a ₹0 buy price: "
                    + ", ".join(zero_cost['Scrip Name'].head(6).tolist())
                    + ". The statement's amount column wasn't read correctly, so the "
                      "import is blocked to protect your existing data."
                )

            col_info, col_btn = st.columns([3, 1])
            with col_info:
                st.markdown(
                    f"**{len(to_import)}** holdings to import | "
                    f"Total invested: **₹{total_invested:,.2f}**"
                )
            with col_btn:
                can_import = missing_tickers.empty and not to_import.empty and zero_cost.empty
                if st.button(
                    "✅ Confirm Import",
                    key=f"rw_confirm_{sc_id}",
                    disabled=not can_import,
                    type="primary",
                ):
                    # Clear all existing active holdings
                    db.delete_all_active_holdings(sc_id)

                    # Insert calculated holdings
                    for _, row in to_import.iterrows():
                        ticker = row['NSE Ticker'].strip().upper()
                        qty = float(row['Net Qty'])
                        avg = float(row['Avg Cost (₹)'])
                        inv = float(row['Invested (₹)'])
                        wt = round(inv / total_invested * 100, 2) if total_invested > 0 else 0.0
                        db.add_holding(
                            smallcase_id=sc_id,
                            ticker=ticker,
                            scrip_name=row['Scrip Name'],
                            industry='',
                            weightage=wt,
                            buy_price=avg,
                            buy_date=date.today().strftime('%Y-%m-%d'),
                            units=qty,
                            stop_loss=0.0,
                        )

                    # Sync total investable amount to statement total
                    db.update_smallcase(sc_id, total_investable_amount=total_invested)
                    st.cache_data.clear()
                    st.success(
                        f"✅ Imported {len(to_import)} holdings. "
                        f"Investable amount updated to ₹{total_invested:,.2f}"
                    )
                    st.rerun()

        except Exception as e:
            st.error(f"Error parsing file: {e}")
            import traceback
            st.code(traceback.format_exc())


# ── Individual Smallcase View ──────────────────────────────────────────────

def render_smallcase(sc: dict):
    sc_id = sc["id"]
    is_design = bool(sc["is_design_mode"])

    # Header
    mode_badge = "🧪 DESIGN MODE" if is_design else "🟢 LIVE"
    st.title(f"{sc['name']}  ·  {mode_badge}")
    st.caption(sc["description"])

    _rename_box = st.popover("✏️ Rename folio") if hasattr(st, "popover") \
        else st.expander("✏️ Rename folio")
    with _rename_box:
        new_name = st.text_input("New name", value=sc["name"], key=f"rename_{sc_id}")
        if st.button("💾 Save name", key=f"rename_save_{sc_id}"):
            nn = new_name.strip()
            if not nn:
                st.error("Name can't be empty.")
            elif nn != sc["name"]:
                if any(s["name"] == nn for s in all_sc if s["id"] != sc_id):
                    st.error("Another folio already has that name.")
                else:
                    db.update_smallcase(sc_id, name=nn)
                    icon = "🧪" if is_design else "📁"
                    st.session_state["nav"] = f"{icon} {nn}"
                    st.rerun()

    # Settings row
    col_s1, col_s2, col_s3, col_s4, col_s5 = st.columns([2, 1, 1, 1, 1])
    with col_s1:
        auto_min = None
        if uses_min_investable(sc):
            auto_on = st.toggle(
                "Auto: smallcase minimum investment", value=True, key=f"amt_auto_{sc_id}",
                help="Largest of CMP ÷ weight across constituents — the least "
                     "capital that buys at least one share of every stock. "
                     "LIQUIDCASE is excluded. Recomputed with live prices.")
            if auto_on:
                auto_min = smallcase_min_investable(db.get_holdings(sc_id))

        if auto_min:
            new_amount = auto_min["amount"]
            st.markdown(
                f"<div style='font-size:13px;color:#8899a6;margin-top:-4px;'>"
                f"Total Investable Amount</div>"
                f"<div style='font-size:24px;font-weight:700;color:#f5e6a8;'>"
                f"₹{new_amount:,.0f}</div>"
                f"<div style='font-size:11.5px;color:#8899a6;'>set by "
                f"<b>{auto_min['name']}</b> — ₹{auto_min['price']:,.2f} at "
                f"{auto_min['weight']:.2f}%</div>",
                unsafe_allow_html=True)
            # Persist so the Master Dashboard and other views see the same figure
            if abs(new_amount - float(sc["total_investable_amount"] or 0)) >= 1:
                db.update_smallcase(sc_id, total_investable_amount=new_amount)
        else:
            new_amount = st.number_input(
                "Total Investable Amount (₹)",
                value=float(sc["total_investable_amount"]),
                min_value=0.0, step=10000.0, key=f"amt_{sc_id}",
            )
            if new_amount != sc["total_investable_amount"]:
                db.update_smallcase(sc_id, total_investable_amount=new_amount)
                st.rerun()
    with col_s2:
        if is_design:
            if st.button("🚀 Deploy (Go Live)", key=f"deploy_{sc_id}"):
                db.deploy_smallcase(sc_id)
                st.success("Deployed! Refresh to see changes.")
                st.rerun()
        elif not auto_min:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("📈 Sync to Market Value", key=f"sync_{sc_id}",
                         help="Update Investable Amount to current portfolio market value"):
                # Calculate current market value
                _h = db.get_holdings(sc_id)
                if not _h.empty:
                    _t = build_holdings_table(_h, new_amount)
                    if not _t.empty:
                        mv = round(_t["Market Value"].sum(), 2)
                        db.update_smallcase(sc_id, total_investable_amount=mv)
                        st.success(f"Investable Amount synced to ₹{mv:,.2f}")
                        st.rerun()
    with col_s3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh Prices", key=f"refresh_{sc_id}"):
            st.cache_data.clear()
            st.rerun()
    with col_s4:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🧮 Recalc Units", key=f"recalc_{sc_id}",
                     help="Recalculate units for ALL holdings: (weightage% × Investable Amount) / buy_price. "
                          "Use this when Invested Amount doesn't match the smallcase platform."):
            _h = db.get_holdings(sc_id)
            if not _h.empty:
                updated = 0
                for _, h in _h.iterrows():
                    if h["buy_price"] > 0 and h["weightage"] > 0:
                        new_units = round((h["weightage"] / 100 * new_amount) / h["buy_price"], 4)
                        db.update_holding(int(h["id"]), units=new_units)
                        updated += 1
                st.success(f"Recalculated units for {updated} holdings against ₹{new_amount:,.2f}")
                st.rerun()
    with col_s5:
        st.markdown("<br>", unsafe_allow_html=True)
        confirm_key = f"confirm_del_{sc_id}"
        if st.session_state.get(confirm_key):
            st.caption(f"Delete **{sc['name']}**?")
            dc1, dc2 = st.columns(2)
            if dc1.button("✅ Yes", key=f"del_yes_{sc_id}", type="primary"):
                db.delete_smallcase(sc_id)
                st.session_state.pop(confirm_key, None)
                st.session_state["nav"] = "🏠 Master Dashboard"
                st.rerun()
            if dc2.button("✖ No", key=f"del_no_{sc_id}"):
                st.session_state.pop(confirm_key, None)
                st.rerun()
        else:
            if st.button("🗑️ Delete", key=f"del_{sc_id}",
                         help="Permanently deletes this folio and all its holdings"):
                st.session_state[confirm_key] = True
                st.rerun()

    # ── Group assignment row ────────────────────────────────────────────────
    gcol1, gcol2 = st.columns([2, 4])
    with gcol1:
        # Collect all existing group names for a handy dropdown
        existing_groups = sorted({
            s.get("group_name", "").strip()
            for s in db.get_all_smallcases()
            if s.get("group_name", "").strip()
        })
        current_group = (sc.get("group_name") or "").strip()
        # Selectbox with "＋ New group…" option + current value pre-selected
        options = existing_groups if existing_groups else []
        if current_group and current_group not in options:
            options = [current_group] + options
        options_with_new = options + ["＋ New group…"]
        default_idx = options_with_new.index(current_group) if current_group in options_with_new else 0
        chosen = st.selectbox(
            "📂 Group",
            options=options_with_new,
            index=default_idx,
            key=f"grp_sel_{sc_id}",
            help="Assign this folio to a group for the Master Dashboard view",
        )
    with gcol2:
        if chosen == "＋ New group…":
            new_group_name = st.text_input(
                "New group name",
                placeholder="e.g. Smallcase / App / R Wadiwala",
                key=f"grp_new_{sc_id}",
            )
            if st.button("💾 Save Group", key=f"grp_save_{sc_id}"):
                if new_group_name.strip():
                    db.update_smallcase(sc_id, group_name=new_group_name.strip())
                    st.success(f"Group set to '{new_group_name.strip()}'")
                    st.rerun()
        else:
            st.markdown("<br>", unsafe_allow_html=True)
            if chosen != current_group:
                if st.button("💾 Save Group", key=f"grp_save_{sc_id}"):
                    db.update_smallcase(sc_id, group_name=chosen)
                    st.success(f"Group set to '{chosen}'")
                    st.rerun()

    total_amount = new_amount

    # ── Action bar ──────────────────────────────────────────────────────────
    # Compact toggle buttons instead of full-width expanders; the selected
    # panel renders below. Clicking an active button closes it again.
    is_rw = (sc.get("group_name") or "").strip().lower() == "r wadiwala"
    panel_key = f"panel_{sc_id}"
    active_panel = st.session_state.get(panel_key)

    def _panel_button(label: str, name: str, col, help_text: str):
        with col:
            if st.button(
                label, key=f"btn_{name}_{sc_id}", use_container_width=True,
                type="primary" if active_panel == name else "secondary",
                help=help_text,
            ):
                st.session_state[panel_key] = None if active_panel == name else name
                st.rerun()

    btn_cols = st.columns(4)
    i = 0
    if is_rw:
        _panel_button("📋 Import Statement", "rw", btn_cols[i],
                      "Upload the R Wadiwala transaction statement to rebuild holdings")
        i += 1
    _panel_button("➕ Add Stock", "add", btn_cols[i],
                  "Add a new holding to this folio")
    i += 1
    _panel_button("📰 News", "news", btn_cols[i],
                  "Latest headlines for the stocks in this folio")
    if is_app_folio(sc):
        i += 1
        _panel_button("📋 Call Book", "calls", btn_cols[i],
                      "Set call type, star rating and Buy / Hold / Sell for each call")

    if is_rw and active_panel == "rw":
        _render_rw_import(sc, sc_id, total_amount)

    # ── Add Stock Form ──────────────────────────────────────────────────────
    if active_panel == "add":
        with st.container(border=True):
            # Step 1: Ticker lookup (outside form for instant feedback)
            lookup_key = f"lookup_{sc_id}"
            lc1, lc2 = st.columns([3, 1])
            with lc1:
                ticker_input = st.text_input("Ticker (e.g., RELIANCE, TCS)", key=f"ticker_inp_{sc_id}")
            with lc2:
                st.markdown("<br>", unsafe_allow_html=True)
                lookup_clicked = st.button("🔍 Lookup", key=f"lookup_btn_{sc_id}")

            # Fetch and cache stock info in session_state
            if lookup_clicked and ticker_input:
                with st.spinner(f"Fetching info for {ticker_input.upper()}..."):
                    m = match_ticker(ticker_input)
                    if m["ticker"]:
                        st.session_state[lookup_key] = {
                            "ticker": m["ticker"], "name": m["name"] or m["ticker"],
                            "industry": "", "sector": "",
                        }
                    else:
                        st.session_state.pop(lookup_key, None)
                        show_ticker_problem(ticker_input.strip(), m["options"])

            # Pre-fill defaults from lookup
            looked_up = st.session_state.get(lookup_key, {})
            default_name = looked_up.get("name", "")
            default_industry = looked_up.get("industry", "")
            if looked_up.get("sector") and default_industry:
                default_industry = f"{looked_up['sector']} / {default_industry}"
            elif looked_up.get("sector"):
                default_industry = looked_up["sector"]

            if looked_up:
                st.success(f"Found: **{default_name}** (`{looked_up['ticker']}`)"
                           + (f" — {default_industry}" if default_industry else ""))

            # Step 2: Date picker outside form for auto-price fetch
            add_buy_date = st.date_input("Date of Buy (open price auto-fetched)",
                                          value=date.today(), key=f"add_date_{sc_id}")
            add_date_str = add_buy_date.strftime("%Y-%m-%d")

            # Auto-fetch opening price if we have a ticker
            add_fetched_price = 0.0
            add_liq_fetched = 0.0
            if looked_up.get("ticker"):
                add_fetched_price = fin.fetch_open_price(looked_up["ticker"], add_date_str) or 0.0
                add_liq_fetched = fin.fetch_open_price(db.RESIDUAL_TICKER, add_date_str) or 0.0
                if add_fetched_price > 0:
                    st.success(f"📈 Opening price of **{looked_up['ticker']}** on **{add_date_str}**: **₹{add_fetched_price:,.2f}**")
                else:
                    st.warning(f"Could not fetch price for {looked_up['ticker']} on {add_date_str}. Enter manually.")

            # Step 3: Form with pre-filled values
            with st.form(f"add_stock_{sc_id}"):
                c1, c2 = st.columns(2)
                with c1:
                    scrip_name = st.text_input("Scrip Name", value=default_name)
                    industry = st.text_input("Industry / Sector", value=default_industry)
                    weightage = st.number_input("Target Weightage %", 0.0, 100.0, 5.0, 0.5)
                with c2:
                    buy_price = st.number_input("Buy Price (₹)", 0.0, step=0.5,
                                                 value=float(add_fetched_price),
                                                 help="Auto-filled with opening price. Override if needed.")
                    auto_calc = st.checkbox("Auto-calculate Units from Weightage", value=True)
                    if not auto_calc:
                        manual_units = st.number_input("Manual Units", 0.0, step=1.0)

                sl_col1, sl_col2 = st.columns(2)
                with sl_col1:
                    stop_loss_add = st.number_input(
                        "Stop Loss (₹) — optional",
                        min_value=0.0, step=0.5, value=0.0,
                        help="Row turns red on the dashboard if current price falls to or below this level. Leave 0 to skip."
                    )
                with sl_col2:
                    liq_exit_price = st.number_input(
                        "LIQUIDCASE exit price (₹) — auto-fetched",
                        min_value=0.0, step=0.1,
                        value=float(add_liq_fetched),
                        key=f"add_liq_ep_{sc_id}",
                        help="Auto-filled with LIQUIDCASE opening price on same date. Override if needed."
                    )

                new_call = None
                if is_app_folio(sc):
                    cc1, cc2, cc3 = st.columns(3)
                    with cc1:
                        add_type = st.selectbox("Call Type", list(db.CALL_TYPES),
                                                key=f"add_ctype_{sc_id}")
                    with cc2:
                        add_stars = st.selectbox("Rating (confidence)",
                                                 list(STAR_LABELS.keys()), index=1,
                                                 format_func=lambda s: STAR_LABELS[s],
                                                 key=f"add_cstar_{sc_id}")
                    with cc3:
                        add_target = st.number_input("Target Price (₹) — optional",
                                                     min_value=0.0, step=0.5, value=0.0,
                                                     key=f"add_ctgt_{sc_id}")
                    st.caption("New calls always start as **BUY**.")
                    new_call = {"call_type": add_type, "star_rating": int(add_stars),
                                "call_status": "BUY", "target_price": float(add_target)}

                add_anyway = st.checkbox("Add even if no live price is found",
                                         key=f"add_anyway_{sc_id}",
                                         help="For new listings Yahoo doesn't carry yet")
                add_submitted = st.form_submit_button("Add Stock")
                add_match = match_ticker(ticker_input) if add_submitted and ticker_input else None
                if add_match and not add_match["ticker"] and not add_anyway:
                    show_ticker_problem(ticker_input.strip(), add_match["options"])
                elif add_match:
                    ticker_clean = add_match["ticker"] or ticker_input.strip().upper()
                    if auto_calc:
                        price_for_calc = buy_price if buy_price > 0 else 1
                        units = fin.calculate_units(weightage, total_amount, price_for_calc)
                    else:
                        units = manual_units

                    new_hid = db.add_holding(
                        smallcase_id=sc_id,
                        ticker=ticker_clean,
                        scrip_name=scrip_name if scrip_name else ticker_clean,
                        industry=industry,
                        weightage=weightage,
                        buy_price=buy_price,
                        buy_date=add_date_str,
                        units=units,
                        stop_loss=stop_loss_add,
                    )
                    # Initial call settings — set directly, not logged as a
                    # change (the new entry itself is already in Weekly Update)
                    if new_call and new_hid:
                        db.update_holding(new_hid, **new_call)

                    # Auto-rebalance LIQUIDCASE
                    if ticker_clean != db.RESIDUAL_TICKER:
                        rb = db.rebalance_residual(sc_id, total_amount,
                                                   exit_price=liq_exit_price if liq_exit_price > 0 else None)
                        if rb:
                            st.info(f"🔄 LIQUIDCASE auto-adjusted: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                    f"({rb['delta_units']:+.2f} units)")

                    # Clear lookup cache
                    st.session_state.pop(lookup_key, None)
                    st.success(f"Added {ticker_clean} — {units} units")
                    st.rerun()

    # ── Holdings Table ──────────────────────────────────────────────────────
    holdings = db.get_holdings(sc_id)
    if holdings.empty:
        st.info("No stocks added yet — use **➕ Add Stock** above to add your first holding.")
        return

    # News panel (rendered here so it can use this folio's holdings)
    if active_panel == "news":
        _render_folio_news(sc, sc_id, holdings)

    table = build_holdings_table(holdings, total_amount, is_design)

    if active_panel == "calls" and is_app_folio(sc) and not table.empty:
        _render_call_book(sc, sc_id, table)

    if table.empty:
        st.warning("Could not build table. Check your data.")
        return

    no_price = table[table["_no_price"]]
    if not no_price.empty:
        st.warning("⚠️ No live price for: "
                   + ", ".join(f"{r['Scrip Name']} (`{r['Ticker']}`)"
                               for _, r in no_price.iterrows())
                   + ". These show your buy price, so their P/L reads 0. If it persists after "
                     "🔄 Refresh Prices, the ticker is probably wrong.")

    # Summary metrics
    total_inv = table["Invested Amount"].sum()
    total_mv = table["Market Value"].sum()
    unrealized_pl = table["P/L"].sum()
    realized_info = db.get_realized_pnl(sc_id)
    realized_pl = realized_info["total_realized"]
    total_pl = unrealized_pl + realized_pl
    total_pl_pct = round(total_pl / total_inv * 100, 2) if total_inv > 0 else 0
    total_wt = table["Weightage %"].sum()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Invested", format_inr(total_inv))
    with c2:
        metric_card("Market Value", format_inr(total_mv),
                     "profit" if total_mv >= total_inv else "loss")
    with c3:
        metric_card("Unrealized P/L", format_inr(unrealized_pl),
                     "profit" if unrealized_pl >= 0 else "loss")
    with c4:
        metric_card("Realized P/L", format_inr(realized_pl),
                     "profit" if realized_pl >= 0 else "loss")

    c5, c6, c7 = st.columns(3)
    with c5:
        metric_card("Total P/L", f"{format_inr(total_pl)} ({total_pl_pct}%)",
                     "profit" if total_pl >= 0 else "loss")
    with c6:
        metric_card("Stocks", str(len(table)))
    with c7:
        wt_class = "profit" if abs(total_wt - 100) < 1 else "loss"
        metric_card("Total Weightage", f"{total_wt:.1f}%", wt_class)

    # ── Insight strip ───────────────────────────────────────────────────────
    st.markdown("---")
    render_insight_strip(table)

    st.markdown("---")

    # Main holdings table
    hdr_l, hdr_r = st.columns([3, 2])
    with hdr_l:
        st.subheader("Holdings")
    with hdr_r:
        show_all = st.toggle(
            "Show all details", value=False, key=f"cols_all_{sc_id}",
            help="Adds Buy Date, Days Held, XIRR and per-share daily change.",
        )

    display_cols = ["Scrip Name", "Ticker", "Weightage %", "Units",
                    "Buy Date", "Buy Price", "Current Price",
                    "Invested Amount", "Market Value", "P/L", "P/L %",
                    "Days Held", "XIRR %", "Today Chg", "% Chg", "Industry"]
    display_df = table[display_cols].copy()

    # Copy stop-loss columns from table into display_df
    display_df["Stop Loss"] = table["Stop Loss"].values
    display_df["🚨 SL Hit"] = table["🚨 SL Hit"].values
    display_df["_sl_triggered"] = table["_sl_triggered"].values

    # Build a TradingView URL with the scrip name embedded as a URL fragment.
    def _stock_link(row) -> str:
        clean = str(row["Ticker"]).replace(".NS", "").replace(".BO", "")
        if clean == db.RESIDUAL_TICKER:
            return f"https://www.tradingview.com/symbols/NSE-LIQUIDBEES/#~{row['Scrip Name']}"
        return f"https://www.tradingview.com/chart/?symbol=NSE%3A{clean}#~{row['Scrip Name']}"

    display_df["Stock"] = display_df.apply(_stock_link, axis=1)

    # Grab sl_flags before dropping the internal column
    sl_flags = display_df["_sl_triggered"].tolist()

    # Only show Stop Loss columns when at least one stock has one set
    has_sl = display_df["Stop Loss"].apply(lambda x: x != "").any()
    # Industry is only populated if the user typed it in (no longer auto-fetched)
    has_industry = display_df["Industry"].astype(str).str.strip().ne("").any()

    if show_all:
        final_cols = ["Stock", "Weightage %", "Units", "Buy Date", "Buy Price",
                      "Current Price", "Stop Loss", "🚨 SL Hit",
                      "Invested Amount", "Market Value", "P/L",
                      "P/L %", "Days Held", "XIRR %", "Today Chg", "% Chg", "Industry"]
    else:
        # Compact view: the columns needed to judge a position at a glance
        final_cols = ["Stock", "Weightage %", "Units", "Buy Price", "Current Price",
                      "Stop Loss", "🚨 SL Hit", "Invested Amount", "Market Value",
                      "P/L", "P/L %", "% Chg"]

    if not has_sl:
        final_cols = [c for c in final_cols if c not in ("Stop Loss", "🚨 SL Hit")]
    if not has_industry:
        final_cols = [c for c in final_cols if c != "Industry"]

    # App calls: show call type, confidence and the live Buy/Hold/Sell signal
    app_view = is_app_folio(sc)
    if app_view:
        display_df["Call"] = table["Status"].values
        display_df["Rating"] = [stars_str(s) for s in table["Stars"]]
        display_df["Type"] = [t or "—" for t in table["Type"]]
        display_df["Target"] = table["Target"].values
        display_df["Upside %"] = [
            round((tg / cp - 1) * 100, 2) if tg and cp else None
            for tg, cp in zip(table["Target"], table["Current Price"])]
        final_cols = final_cols[:1] + ["Call", "Rating", "Type"] + final_cols[1:]
        cp_at = final_cols.index("Current Price") + 1 if "Current Price" in final_cols \
            else len(final_cols)
        final_cols = final_cols[:cp_at] + ["Target", "Upside %"] + final_cols[cp_at:]

    display_df = display_df[[c for c in final_cols if c in display_df.columns]]

    def _highlight_sl(row):
        """Turn entire row red if stop loss is triggered."""
        idx = row.name
        if idx < len(sl_flags) and sl_flags[idx]:
            return ["background-color: rgba(255,50,50,0.25); color: #ff8080"] * len(row)
        return [""] * len(row)

    def _pct_or_dash(x):
        """XIRR is blank for same-day/invalid holdings — render as an em dash."""
        return f"{x:.2f}%" if isinstance(x, (int, float)) else "—"

    fmt = {
        "Weightage %": "{:.1f}%",
        "Units": "{:.2f}",
        "Buy Price": "₹{:,.2f}",
        "Current Price": "₹{:,.2f}",
        "Invested Amount": "₹{:,.0f}",
        "Market Value": "₹{:,.0f}",
        "P/L": "₹{:,.0f}",
        "P/L %": "{:.2f}%",
        "XIRR %": _pct_or_dash,
        "Today Chg": "₹{:,.2f}",
        "% Chg": "{:.2f}%",
    }
    if has_sl:
        fmt["Stop Loss"] = lambda x: f"₹{x:,.2f}" if isinstance(x, (int, float)) and x > 0 else ""
    fmt["Target"] = lambda x: f"₹{x:,.2f}" if isinstance(x, (int, float)) and x > 0 else "—"
    fmt["Upside %"] = lambda x: f"{x:+.1f}%" if isinstance(x, (int, float)) and not pd.isna(x) else "—"
    # Restrict to columns actually present in the chosen view
    fmt = {k: v for k, v in fmt.items() if k in display_df.columns}
    pnl_cols = [c for c in ("P/L", "P/L %", "XIRR %", "Today Chg", "% Chg", "Upside %")
                if c in display_df.columns]

    # Keep the stock name visible while scrolling right (Streamlit >= 1.43)
    stock_col_kw = dict(
        help="Click the stock name to open its chart on TradingView",
        display_text=r"#~(.+)$",
        width="medium",
    )
    try:
        stock_col = st.column_config.LinkColumn("Stock 📈", pinned=True, **stock_col_kw)
    except TypeError:
        stock_col = st.column_config.LinkColumn("Stock 📈", **stock_col_kw)

    styler = (display_df.style
              .apply(_highlight_sl, axis=1)
              .map(color_pnl, subset=pnl_cols)
              .format(fmt))
    if "Call" in display_df.columns:
        styler = styler.map(
            lambda v: f"color: {STATUS_COLOR.get(v, '#cfd8e3')}; font-weight: 700",
            subset=["Call"])
    if "Rating" in display_df.columns:
        styler = styler.map(lambda v: "color: #d4af37", subset=["Rating"])

    st.dataframe(
        styler,
        width="stretch", hide_index=True,
        height=min(560, 50 + 35 * len(display_df)),
        column_config={"Stock": stock_col},
    )
    st.caption(
        "Click any column header to sort. "
        + ("Showing all columns." if show_all
           else "Compact view — turn on **Show all details** for Buy Date, Days Held and XIRR.")
    )

    # ── Visual breakdown ────────────────────────────────────────────────────
    with st.expander("📊 Visual Breakdown", expanded=False):
        render_portfolio_charts(table)

    # ── Portfolio statement / export ────────────────────────────────────────
    with st.expander("📄 Portfolio Statement (share / export)", expanded=False):
        st.markdown(f"### {sc['name']} — Portfolio Statement")
        st.caption(f"As on {datetime.now().strftime('%d %b %Y, %I:%M %p')}")

        sm1, sm2, sm3, sm4 = st.columns(4)
        sm1.metric("Invested", format_inr(total_inv))
        sm2.metric("Market Value", format_inr(total_mv))
        sm3.metric("Total P/L", format_inr(total_pl), f"{total_pl_pct:+.2f}%")
        sm4.metric("Holdings", str(len(table)))

        summary = {
            "Invested": round(float(total_inv), 2),
            "Market Value": round(float(total_mv), 2),
            "Unrealized P/L": round(float(unrealized_pl), 2),
            "Realized P/L": round(float(realized_pl), 2),
            "Total P/L": round(float(total_pl), 2),
            "Total P/L %": round(float(total_pl_pct), 2),
            "Holdings": len(table),
        }

        xls_bytes = build_portfolio_excel(table, sc["name"], summary)
        stamp = datetime.now().strftime("%Y%m%d")
        safe_name = "".join(ch if ch.isalnum() else "_" for ch in sc["name"])
        if xls_bytes:
            st.download_button(
                "⬇️ Download Excel Statement", data=xls_bytes,
                file_name=f"{safe_name}_statement_{stamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"xls_dl_{sc_id}",
            )
        else:
            csv_cols = [c for c in EXPORT_COLS if c in table.columns]
            st.download_button(
                "⬇️ Download CSV Statement",
                data=table[csv_cols].to_csv(index=False).encode("utf-8"),
                file_name=f"{safe_name}_statement_{stamp}.csv",
                mime="text/csv", key=f"csv_dl_{sc_id}",
            )
        st.caption("Tip: use your browser's Print (Ctrl+P) on this page to save a PDF.")

    # ── Edit / Delete / Exit Actions ────────────────────────────────────────
    st.subheader("Manage Holdings")
    tab_edit, tab_add_more, tab_reduce, tab_exit, tab_delete = st.tabs(
        ["✏️ Edit", "➕ Add More (Average)", "📉 Reduce Position", "🚪 Exit Position", "🗑️ Delete"]
    )

    stock_options = {f"{r['Scrip Name']} ({r['Ticker']})": r["ID"] for _, r in table.iterrows()}

    # Helper to show current stock summary
    def _stock_summary(h_id):
        row = table[table["ID"] == h_id].iloc[0]
        # Get stop_loss from the raw holdings df (not display table)
        raw_row = holdings[holdings["id"] == h_id]
        sl = float(raw_row["stop_loss"].iloc[0]) if not raw_row.empty and "stop_loss" in raw_row.columns else 0.0
        # The display table rounds units to 2 decimals; trades need the exact figure
        exact = not is_design and not raw_row.empty
        return row, {
            "wt": float(row["Weightage %"]),
            "bp": float(raw_row["buy_price"].iloc[0]) if exact else float(row["Buy Price"]),
            "ind": str(row["Industry"]),
            "units": float(raw_row["units"].iloc[0]) if exact else float(row["Units"]),
            "inv": float(row["Invested Amount"]),
            "sl": sl,
        }

    with tab_edit:
        if stock_options:
            sel = st.selectbox("Select stock to edit", list(stock_options.keys()), key=f"edit_sel_{sc_id}")
            h_id = stock_options[sel]
            sel_row, cur = _stock_summary(h_id)

            st.caption(
                f"Current: Weightage **{cur['wt']}%** · Buy Price **₹{cur['bp']:,.2f}** · "
                f"Units **{cur['units']:.2f}** · Invested **₹{cur['inv']:,.2f}** · "
                f"Industry **{cur['ind']}**"
            )

            with st.form(f"edit_form_{sc_id}_{h_id}"):
                st.markdown("*Direct replacement — changes overwrite existing values. This is for "
                            "corrections only: for an actual buy or sell use **Add More** or "
                            "**Reduce**, which update units and average price.*")
                ec1, ec2 = st.columns(2)
                with ec1:
                    new_wt = st.number_input("Weightage %", 0.0, 100.0, value=cur["wt"], step=0.5,
                                             key=f"ewt_{sc_id}_{h_id}")
                    new_bp = st.number_input("Buy Price (₹)", 0.0, value=cur["bp"], step=0.5,
                                             key=f"ebp_{sc_id}_{h_id}")
                    new_sl = st.number_input("Stop Loss (₹) — 0 to remove",
                                             min_value=0.0, value=cur["sl"], step=0.5,
                                             key=f"esl_{sc_id}_{h_id}",
                                             help="Row turns red when current price ≤ this value. Set 0 to disable.")
                with ec2:
                    new_ind = st.text_input("Industry", value=cur["ind"], key=f"eind_{sc_id}_{h_id}")
                    new_units = st.number_input("Units", 0.0, value=cur["units"], step=1.0,
                                                key=f"eunits_{sc_id}_{h_id}")

                recalc_units = st.checkbox("Recalculate units from weightage",
                                           value=False, key=f"erecalc_{sc_id}_{h_id}",
                                           help="Units = (Weightage% × Investable Amount) / Buy Price")

                # Show LIQUIDCASE exit price if editing a non-LIQUIDCASE stock's weightage
                liq_ep_edit = 0.0
                if sel_row["Ticker"] != db.RESIDUAL_TICKER:
                    liq_ep_edit = st.number_input(
                        "LIQUIDCASE exit price (₹) — for auto-rebalance",
                        min_value=0.0, step=0.1, value=0.0,
                        key=f"eliq_{sc_id}_{h_id}",
                        help="Price at which LIQUIDCASE units are sold/bought. Leave 0 to use buy price."
                    )

                if st.form_submit_button("Update"):
                    updates = {}
                    if new_wt != cur["wt"]:
                        updates["weightage"] = new_wt
                    if new_bp != cur["bp"]:
                        updates["buy_price"] = new_bp
                    if new_ind != cur["ind"]:
                        updates["industry"] = new_ind
                    if new_sl != cur["sl"]:
                        updates["stop_loss"] = new_sl

                    if recalc_units:
                        bp = new_bp if new_bp > 0 else cur["bp"]
                        updates["units"] = fin.calculate_units(new_wt, total_amount, bp)
                    elif new_units != cur["units"]:
                        updates["units"] = new_units

                    if updates:
                        db.update_holding(h_id, **updates)

                        # App calls: stop-loss / weight revisions are subscriber news
                        if is_app_folio(sc) and sel_row["Ticker"] != db.RESIDUAL_TICKER \
                                and hasattr(db, "log_call_change"):
                            today_s = date.today().strftime("%Y-%m-%d")
                            if "stop_loss" in updates:
                                db.log_call_change(h_id, sc_id, "stop_loss", cur["sl"],
                                                   updates["stop_loss"], today_s)
                            if "weightage" in updates:
                                db.log_call_change(h_id, sc_id, "weightage", cur["wt"],
                                                   updates["weightage"], today_s)

                        # Auto-rebalance LIQUIDCASE if weightage changed on a non-LIQUIDCASE stock
                        if "weightage" in updates and sel_row["Ticker"] != db.RESIDUAL_TICKER:
                            rb = db.rebalance_residual(sc_id, total_amount,
                                                       exit_price=liq_ep_edit if liq_ep_edit > 0 else None)
                            if rb:
                                st.info(f"🔄 LIQUIDCASE: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                        f"({rb['delta_units']:+.2f} units)")

                        st.success("Updated!")
                        st.rerun()
                    else:
                        st.info("No changes detected.")

    with tab_add_more:
        st.markdown("**Add more quantity to an existing position (average up/down)**")
        st.markdown(
            "> Pick a date → opening price is auto-fetched. "
            "The system calculates new total units and weighted average buy price."
        )
        if stock_options:
            sel_avg = st.selectbox("Select stock to add more", list(stock_options.keys()),
                                   key=f"avg_sel_{sc_id}")
            h_id_avg = stock_options[sel_avg]
            sel_row_avg, cur_avg = _stock_summary(h_id_avg)
            avg_ticker = sel_row_avg["Ticker"]

            st.caption(
                f"Current: Weightage **{cur_avg['wt']}%** · "
                f"Avg Buy Price **₹{cur_avg['bp']:,.2f}** · "
                f"Units **{cur_avg['units']:.2f}** · "
                f"Invested **₹{cur_avg['inv']:,.2f}**"
            )

            # Date picker OUTSIDE form — triggers auto-fetch
            avg_date = st.date_input("Date of Buy (open price auto-fetched)",
                                      value=date.today(), key=f"adate_{sc_id}")
            avg_date_str = avg_date.strftime("%Y-%m-%d")

            # Auto-fetch opening price for the selected date
            fetched_avg_price = fin.fetch_open_price(avg_ticker, avg_date_str) or 0.0
            if fetched_avg_price > 0:
                st.success(f"📈 Opening price of **{avg_ticker}** on **{avg_date_str}**: **₹{fetched_avg_price:,.2f}**")
            else:
                st.warning(f"Could not fetch price for {avg_ticker} on {avg_date_str}. Enter manually below.")

            # Also fetch LIQUIDCASE price for same date
            liq_price_avg = fin.fetch_open_price(db.RESIDUAL_TICKER, avg_date_str) or 0.0

            with st.form(f"avg_form_{sc_id}_{h_id_avg}"):
                ac1, ac2 = st.columns(2)
                with ac1:
                    add_wt = st.number_input(
                        "Additional Weightage %", 0.0, 100.0, value=0.0, step=0.5,
                        key=f"awt_{sc_id}_{h_id_avg}",
                        help="Extra weightage to add (e.g., 3% on top of existing 7%)"
                    )
                with ac2:
                    add_bp = st.number_input(
                        "Buy Price for new tranche (₹)", 0.0, step=0.5,
                        value=float(fetched_avg_price),
                        key=f"abp_{sc_id}_{h_id_avg}_{avg_date_str}",
                        help="Auto-filled with opening price. Override if needed."
                    )

                # Preview
                if add_wt > 0 and add_bp > 0:
                    p = plan_add(cur_avg["units"], cur_avg["bp"], cur_avg["wt"],
                                 add_wt, add_bp, total_amount)
                    add_units, new_total_units, new_total_wt = p["add_units"], p["units"], p["wt"]
                    old_cost, new_cost, new_avg_price = p["old_cost"], p["add_cost"], p["avg"]

                    st.markdown("---")
                    st.markdown("**Preview after averaging:**")
                    pc1, pc2, pc3, pc4 = st.columns(4)
                    pc1.metric("New Weightage", f"{new_total_wt:.1f}%", f"+{add_wt:.1f}%")
                    pc2.metric("New Units", f"{new_total_units:.2f}", f"+{add_units:.2f}")
                    pc3.metric("Avg Buy Price", f"₹{new_avg_price:,.2f}",
                               f"{'↑' if new_avg_price > cur_avg['bp'] else '↓'} from ₹{cur_avg['bp']:,.2f}")
                    pc4.metric("Total Invested", f"₹{old_cost + new_cost:,.2f}",
                               f"+₹{new_cost:,.2f}")

                # LIQUIDCASE exit price for rebalancing
                liq_ep_avg = 0.0
                if sel_row_avg["Ticker"] != db.RESIDUAL_TICKER:
                    liq_ep_avg = st.number_input(
                        "LIQUIDCASE exit price (₹) — auto-fetched",
                        min_value=0.0, step=0.1,
                        value=float(liq_price_avg),
                        key=f"aliq_{sc_id}_{h_id_avg}_{avg_date_str}",
                        help="Auto-filled with LIQUIDCASE opening price on same date. Override if needed."
                    )

                if st.form_submit_button("Add & Average"):
                    if add_wt <= 0 or add_bp <= 0:
                        st.error("Please enter both additional weightage and buy price.")
                    else:
                        p = plan_add(cur_avg["units"], cur_avg["bp"], cur_avg["wt"],
                                     add_wt, add_bp, total_amount)
                        add_units, new_total_units, new_total_wt = p["add_units"], p["units"], p["wt"]
                        new_avg_price = p["avg"]

                        db.update_holding(h_id_avg,
                                          weightage=new_total_wt,
                                          units=new_total_units,
                                          buy_price=new_avg_price)

                        # Log the BUY transaction
                        db.log_transaction(h_id_avg, sc_id, avg_ticker, 'BUY', add_units, add_bp, avg_date_str)

                        # Auto-rebalance LIQUIDCASE
                        if sel_row_avg["Ticker"] != db.RESIDUAL_TICKER:
                            rb = db.rebalance_residual(sc_id, total_amount,
                                                       exit_price=liq_ep_avg if liq_ep_avg > 0 else None)
                            if rb:
                                st.info(f"🔄 LIQUIDCASE: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                        f"({rb['delta_units']:+.2f} units)")

                        st.success(
                            f"Averaged! New: {new_total_wt:.1f}% · "
                            f"{new_total_units:.2f} units · "
                            f"Avg Price ₹{new_avg_price:,.2f}"
                        )
                        st.rerun()

    with tab_reduce:
        st.markdown("**Reduce weightage of a stock (partial sell)**")
        st.markdown(
            "> Pick a date → opening price is auto-fetched as exit price. "
            "The freed weightage automatically flows back to LIQUIDCASE."
        )
        if stock_options:
            # Filter out LIQUIDCASE from reduce options
            reduce_options = {k: v for k, v in stock_options.items()
                              if not k.endswith(f"({db.RESIDUAL_TICKER})")}

            if reduce_options:
                sel_red = st.selectbox("Select stock to reduce", list(reduce_options.keys()),
                                       key=f"red_sel_{sc_id}")
                h_id_red = reduce_options[sel_red]
                sel_row_red, cur_red = _stock_summary(h_id_red)
                red_ticker = sel_row_red["Ticker"]

                st.caption(
                    f"Current: Weightage **{cur_red['wt']}%** · "
                    f"Avg Buy Price **₹{cur_red['bp']:,.2f}** · "
                    f"Units **{cur_red['units']:.2f}** · "
                    f"Invested **₹{cur_red['inv']:,.2f}**"
                )

                # Date picker OUTSIDE form — triggers auto-fetch
                red_date = st.date_input("Date of Reduction (open price auto-fetched)",
                                          value=date.today(), key=f"rdt_{sc_id}")
                red_date_str = red_date.strftime("%Y-%m-%d")

                # Auto-fetch opening price
                fetched_red_price = fin.fetch_open_price(red_ticker, red_date_str) or 0.0
                if fetched_red_price > 0:
                    st.success(f"📉 Opening price of **{red_ticker}** on **{red_date_str}**: **₹{fetched_red_price:,.2f}**")
                else:
                    st.warning(f"Could not fetch price for {red_ticker} on {red_date_str}. Enter manually below.")

                # Also fetch LIQUIDCASE price for same date
                liq_price_red = fin.fetch_open_price(db.RESIDUAL_TICKER, red_date_str) or 0.0

                with st.form(f"reduce_form_{sc_id}_{h_id_red}"):
                    rc1, rc2 = st.columns(2)
                    with rc1:
                        new_wt_red = st.number_input(
                            "New Weightage %", 0.0, cur_red["wt"],
                            value=cur_red["wt"], step=0.5,
                            key=f"rwt_{sc_id}_{h_id_red}",
                            help=f"Current: {cur_red['wt']}%. Set lower to reduce."
                        )
                    with rc2:
                        red_exit_price = st.number_input(
                            "Exit Price for sold units (₹)", 0.0, step=0.5,
                            value=float(fetched_red_price),
                            key=f"rep_{sc_id}_{h_id_red}_{red_date_str}",
                            help="Auto-filled with opening price. Override if needed."
                        )

                    # Preview
                    wt_diff = cur_red["wt"] - new_wt_red
                    if wt_diff > 0 and red_exit_price > 0:
                        p = plan_reduce(cur_red["units"], cur_red["wt"], new_wt_red)
                        new_units_red, sold_units = p["units"], p["sold"]
                        sell_value = round(sold_units * red_exit_price, 2)

                        st.markdown("---")
                        st.markdown("**Preview after reduction:**")
                        pc1, pc2, pc3, pc4 = st.columns(4)
                        pc1.metric("New Weightage", f"{new_wt_red:.1f}%", f"-{wt_diff:.1f}%", delta_color="inverse")
                        pc2.metric("Remaining Units", f"{new_units_red:.2f}", f"-{sold_units:.2f}", delta_color="inverse")
                        pc3.metric("Units Sold", f"{sold_units:.2f}", f"@ ₹{red_exit_price:,.2f}")
                        pc4.metric("Sale Value", f"₹{sell_value:,.2f}")

                    red_app = is_app_folio(sc)
                    red_target, red_note = 0.0, ""
                    if red_app:
                        cur_tg = float(sel_row_red.get("Target") or 0)
                        rt1, rt2 = st.columns([1, 2])
                        with rt1:
                            red_target = st.number_input(
                                "Revised target for remaining (₹)", min_value=0.0, step=0.5,
                                value=cur_tg, key=f"rtg_{sc_id}_{h_id_red}",
                                help="Leave as is to keep the current target.")
                        with rt2:
                            red_note = st.text_input(
                                "Note for subscribers (why)", key=f"rnote_{sc_id}_{h_id_red}",
                                placeholder="e.g. Target 1 of ₹520 achieved; booking 50%")
                        st.caption("The call will be set to **PARTIAL PROFIT BOOKING**.")

                    if st.form_submit_button("Reduce & Rebalance"):
                        if new_wt_red >= cur_red["wt"]:
                            st.error("New weightage must be lower than current. Use 'Add More' to increase.")
                        elif new_wt_red <= 0:
                            st.error("To sell the whole position use the 🚪 Exit Position tab.")
                        elif red_exit_price <= 0:
                            st.error("Please enter the exit price for sold units.")
                        else:
                            p = plan_reduce(cur_red["units"], cur_red["wt"], new_wt_red)
                            new_units_red, sold_units = p["units"], p["sold"]

                            # Update the holding
                            db.update_holding(h_id_red,
                                              weightage=new_wt_red,
                                              units=new_units_red)

                            # Log the partial SELL transaction
                            red_tid = db.log_transaction(h_id_red, sc_id, red_ticker, 'SELL',
                                                         sold_units, red_exit_price, red_date_str)

                            if red_app and hasattr(db, "update_call"):
                                if red_note.strip() and red_tid:
                                    db.set_transaction_rationale(red_tid, red_note.strip())
                                # Status change is automatic (the trade line already says it)
                                db.update_call(h_id_red, sc_id,
                                               {"call_status": db.PARTIAL_PB},
                                               red_date_str, is_auto=True)
                                # A revised target is a deliberate decision — log it openly
                                db.update_call(h_id_red, sc_id,
                                               {"target_price": float(red_target)},
                                               red_date_str, red_note.strip())

                            # Auto-rebalance LIQUIDCASE (freed weightage flows back)
                            rb = db.rebalance_residual(sc_id, total_amount,
                                                       exit_price=liq_price_red if liq_price_red > 0 else None)
                            if rb:
                                st.info(
                                    f"🔄 LIQUIDCASE: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                    f"({rb['delta_units']:+.2f} units)"
                                )

                            st.success(
                                f"Reduced {red_ticker}: "
                                f"{cur_red['wt']:.1f}% → {new_wt_red:.1f}% · "
                                f"Sold {sold_units:.2f} units @ ₹{red_exit_price:,.2f}"
                            )
                            st.rerun()
            else:
                st.info("No stocks to reduce (only LIQUIDCASE in portfolio).")

    with tab_exit:
        if stock_options:
            sel_exit = st.selectbox("Select stock to exit", list(stock_options.keys()), key=f"exit_sel_{sc_id}")
            h_id_exit = stock_options[sel_exit]
            exit_row = table[table["ID"] == h_id_exit].iloc[0]
            exit_ticker = exit_row["Ticker"]

            # Date picker OUTSIDE form — triggers auto-fetch
            exit_date = st.date_input("Exit Date (open price auto-fetched)",
                                       value=date.today(), key=f"exd_{sc_id}")
            exit_date_str = exit_date.strftime("%Y-%m-%d")

            fetched_exit_price = fin.fetch_open_price(exit_ticker, exit_date_str) or 0.0
            if fetched_exit_price > 0:
                st.success(f"📉 Opening price of **{exit_ticker}** on **{exit_date_str}**: **₹{fetched_exit_price:,.2f}**")
            else:
                st.warning(f"Could not fetch price for {exit_ticker} on {exit_date_str}. Enter manually below.")

            with st.form(f"exit_form_{sc_id}_{exit_date_str}"):
                exit_price = st.number_input("Exit Price (₹)", 0.0,
                                              value=float(fetched_exit_price),
                                              key=f"exp_{sc_id}_{h_id_exit}_{exit_date_str}",
                                              help="Auto-filled with opening price. Override if needed.")
                exit_note = ""
                if is_app_folio(sc):
                    exit_note = st.text_input(
                        "Note for subscribers (why)", key=f"exnote_{sc_id}_{h_id_exit}",
                        placeholder="e.g. Final target achieved / stop-loss triggered")
                    st.caption("The call will be set to **SELL**.")
                if st.form_submit_button("Exit Position"):
                    if exit_price <= 0:
                        st.error("Please enter a valid exit price.")
                    else:
                        db.exit_holding(h_id_exit, exit_price, exit_date_str)
                        if is_app_folio(sc) and hasattr(db, "update_call"):
                            db.update_call(h_id_exit, sc_id, {"call_status": "SELL"},
                                           exit_date_str, is_auto=True)
                            if exit_note.strip():
                                tid = db.get_last_transaction_id(h_id_exit, "SELL")
                                if tid:
                                    db.set_transaction_rationale(tid, exit_note.strip())
                        # Auto-rebalance LIQUIDCASE (freed weightage goes back)
                        if exit_ticker != db.RESIDUAL_TICKER:
                            liq_price_exit = fin.fetch_open_price(db.RESIDUAL_TICKER, exit_date_str) or 0.0
                            rb = db.rebalance_residual(sc_id, total_amount,
                                                       exit_price=liq_price_exit if liq_price_exit > 0 else None)
                            if rb:
                                st.info(f"🔄 LIQUIDCASE: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                        f"({rb['delta_units']:+.2f} units)")
                        st.success("Position exited!")
                        st.rerun()

    with tab_delete:
        if stock_options:
            sel_del = st.selectbox("Select stock to delete", list(stock_options.keys()), key=f"del_sel_{sc_id}")
            h_id_del = stock_options[sel_del]
            del_row = table[table["ID"] == h_id_del].iloc[0]
            if st.button("Confirm Delete", key=f"delbtn_{sc_id}"):
                db.delete_holding(h_id_del)
                # Auto-rebalance LIQUIDCASE (freed weightage goes back)
                if del_row["Ticker"] != db.RESIDUAL_TICKER:
                    rb = db.rebalance_residual(sc_id, total_amount)
                    if rb:
                        st.info(f"🔄 LIQUIDCASE: {rb['old_wt']:.1f}% → {rb['new_wt']:.1f}% "
                                f"({rb['delta_units']:+.2f} units)")
                st.success("Deleted!")
                st.rerun()

    st.markdown("---")

    # ── Analytics ───────────────────────────────────────────────────────────
    analytics_open = st.expander("Analytics & Risk Metrics", expanded=False)
    with analytics_open:
        # Fetch stock info for beta, div yield — cached, only runs when expanded
        tickers = table["Ticker"].tolist()
        weightages = table["Weightage %"].tolist()

        infos = fin.fetch_stock_info_batch(tickers)

        betas = [infos[t]["beta"] for t in tickers]
        div_yields = [infos[t]["dividend_yield"] for t in tickers]
        industries = [infos[t]["industry"] if infos[t]["industry"] else table.loc[table["Ticker"] == t, "Industry"].iloc[0] for t in tickers]

        w_beta = fin.calculate_weighted_beta(betas, weightages)
        w_div = fin.calculate_weighted_div_yield(div_yields, weightages)
        sector_conc = fin.get_sector_concentration(industries, weightages)

        ac1, ac2, ac3 = st.columns(3)
        with ac1:
            metric_card("Weighted Avg Beta", f"{w_beta:.3f}" if w_beta else "N/A")
        with ac2:
            metric_card("Weighted Div Yield", f"{w_div:.2f}%")
        with ac3:
            vol = fin.calculate_portfolio_volatility(tickers, weightages)
            metric_card("Portfolio Volatility (1Y)", f"{vol:.2f}%" if vol else "N/A")

        # Sector concentration
        st.subheader("Sector Concentration")
        col_sc1, col_sc2 = st.columns([2, 3])

        with col_sc1:
            for sector, wt in sector_conc.items():
                bar_color = "🔴" if wt > 30 else "🟢"
                st.markdown(f"{bar_color} **{sector}**: {wt:.1f}%")
                if wt > 30:
                    st.markdown(f'<div class="flag-warning">⚠️ Concentration Warning: {sector} is {wt:.1f}% (>30%)</div>',
                                unsafe_allow_html=True)

        with col_sc2:
            if sector_conc:
                fig = px.bar(
                    x=list(sector_conc.values()),
                    y=list(sector_conc.keys()),
                    orientation="h",
                    color=list(sector_conc.values()),
                    color_continuous_scale=["#26a69a", "#ffca28", "#ff5252"],
                    labels={"x": "Weightage %", "y": "Sector"},
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#e0e0e0",
                    height=300,
                    margin=dict(t=10, b=10),
                    showlegend=False,
                    coloraxis_showscale=False,
                    xaxis=dict(showgrid=True, gridcolor="#2d2d44"),
                    yaxis=dict(showgrid=False),
                )
                st.plotly_chart(fig, width="stretch")

    # P/L Heatmap — always visible outside expander
    st.subheader("P/L Heatmap")
    if not table.empty:
        tree_df = table[["Scrip Name", "Industry", "Market Value", "P/L %"]].copy()
        tree_df["abs_mv"] = tree_df["Market Value"].abs().clip(lower=1)
        fig = px.treemap(
            tree_df,
            path=["Industry", "Scrip Name"],
            values="abs_mv",
            color="P/L %",
            color_continuous_scale=["#ff5252", "#ffca28", "#00e676"],
            color_continuous_midpoint=0,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#e0e0e0",
            height=400,
            margin=dict(t=30, b=10, l=10, r=10),
        )
        st.plotly_chart(fig, width="stretch")

    # Realized P/L — closed positions
    if realized_info["details"]:
        st.subheader("Realized P/L · Closed Positions")
        rp_rows = []
        for d in realized_info["details"]:
            rp_rows.append({
                "Scrip Name": d["scrip_name"],
                "Ticker": d["ticker"],
                "Units": round(d["units"], 2),
                "Buy Date": d["buy_date"] or "",
                "Buy Price": d["buy_price"],
                "Exit Date": d["exit_date"] or "",
                "Exit Price": d["exit_price"],
                "Cost": d["cost"],
                "Proceeds": d["proceeds"],
                "Realized P/L": d["pnl"],
                "P/L %": round(d["pnl_pct"], 2),
            })
        rp_df = pd.DataFrame(rp_rows)
        st.dataframe(
            rp_df.style
                .map(color_pnl, subset=["Realized P/L", "P/L %"])
                .format({
                    "Units": "{:.2f}",
                    "Buy Price": "₹{:,.2f}",
                    "Exit Price": "₹{:,.2f}",
                    "Cost": "₹{:,.0f}",
                    "Proceeds": "₹{:,.0f}",
                    "Realized P/L": "₹{:,.0f}",
                    "P/L %": "{:.2f}%",
                }),
            width="stretch", hide_index=True,
        )

    # Transaction log
    st.subheader("Transaction Log")
    txns = db.get_transactions(sc_id)
    if not txns.empty:
        # ── Stock filter + Excel download ───────────────────────────────────
        all_tickers = sorted(txns["ticker"].unique().tolist())
        col_filter, col_dl = st.columns([3, 1])
        with col_filter:
            selected_ticker = st.selectbox(
                "Filter by stock",
                options=["All Stocks"] + all_tickers,
                key=f"txn_filter_{sc_id}",
            )
        # Apply filter
        if selected_ticker == "All Stocks":
            filtered_txns = txns.copy()
        else:
            filtered_txns = txns[txns["ticker"] == selected_ticker].copy()

        # Build display DataFrame
        display_txns = filtered_txns[["transaction_date", "ticker", "action", "units", "price"]].rename(columns={
            "transaction_date": "Date", "ticker": "Ticker", "action": "Action",
            "units": "Units", "price": "Price ₹",
        })
        display_txns["Value ₹"] = (filtered_txns["units"] * filtered_txns["price"]).round(2).values

        st.dataframe(display_txns, width="stretch", hide_index=True)

        # ── Download button (Excel with CSV fallback) ───────────────────────
        file_label = selected_ticker if selected_ticker != "All Stocks" else "All_Stocks"
        sc_name_safe = sc["name"].replace(" ", "_")
        with col_dl:
            st.write("")  # spacing to align with selectbox
            st.write("")
            try:
                import openpyxl  # noqa — ensure it's available
                excel_buf = io.BytesIO()
                with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
                    export_df = display_txns.copy()
                    export_df.to_excel(writer, index=False, sheet_name="Transactions")
                    ws = writer.sheets["Transactions"]
                    for col_cells in ws.columns:
                        max_len = max((len(str(cell.value)) if cell.value else 0) for cell in col_cells)
                        ws.column_dimensions[col_cells[0].column_letter].width = max(max_len + 2, 12)
                excel_buf.seek(0)
                st.download_button(
                    label="⬇️ Download Excel",
                    data=excel_buf,
                    file_name=f"{sc_name_safe}_{file_label}_transactions.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key=f"dl_txn_{sc_id}_{selected_ticker}",
                )
            except Exception:
                # Fallback to CSV if openpyxl unavailable
                csv_bytes = display_txns.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Download CSV",
                    data=csv_bytes,
                    file_name=f"{sc_name_safe}_{file_label}_transactions.csv",
                    mime="text/csv",
                    key=f"dl_txn_{sc_id}_{selected_ticker}",
                )
    else:
        st.info("No transactions recorded yet.")


# ── News ────────────────────────────────────────────────────────────────────

def _news_available() -> bool:
    """Streamlit Cloud sometimes serves a stale finance.py after a deploy, so
    the newest helpers are missing until the environment is rebuilt. Detect
    that instead of crashing with a bare AttributeError."""
    return hasattr(fin, "fetch_stock_news")


def _news_unavailable_notice():
    st.error("📰 News module not loaded yet.")
    st.markdown(
        "The app is running a cached copy of `finance.py` from before the news "
        "feature was added. This clears itself once Streamlit Cloud rebuilds "
        "the environment — usually a minute or two after a deploy.\n\n"
        "If it persists, open **Manage app → ⋮ → Reboot app**."
    )


def _clear_news_cache():
    """Clear cached headlines, tolerating a stale module."""
    try:
        fin.fetch_stock_news.clear()
    except Exception:
        try:
            st.cache_data.clear()
        except Exception:
            pass


def _news_block(scrip_name: str, items: list, badge: str = ""):
    """Render one company's headlines as a compact card."""
    tag = (f"<span style='font-size:10px;color:#8899a6;border:1px solid rgba(255,255,255,.12);"
           f"border-radius:10px;padding:1px 7px;margin-left:8px;'>{badge}</span>"
           if badge else "")
    st.markdown(
        f"<div style='margin:14px 0 4px;'>"
        f"<span style='font-size:13px;font-weight:700;color:#d4af37;"
        f"letter-spacing:.4px;'>{scrip_name}</span>{tag}</div>",
        unsafe_allow_html=True,
    )
    if not items:
        st.markdown(
            "<div style='font-size:12px;color:#6b7785;padding:2px 0 6px;'>"
            "No recent headlines.</div>", unsafe_allow_html=True)
        return
    for it in items:
        meta = " · ".join(x for x in (it.get("source", ""),
                                      fin.news_time_ago(it.get("published"))) if x)
        st.markdown(
            f"<div style='padding:5px 0 6px;border-bottom:1px solid rgba(255,255,255,.05);'>"
            f"<a href='{it['link']}' target='_blank' style='color:#dbe4ee;"
            f"text-decoration:none;font-size:13.5px;line-height:1.45;'>{it['title']}</a>"
            f"<div style='font-size:11px;color:#7d8895;margin-top:2px;'>{meta}</div></div>",
            unsafe_allow_html=True,
        )


def _collect_news(pairs: list, per_stock: int, show_progress: bool = True):
    """pairs: list of (scrip_name, ticker, badge). Returns list of tuples with items."""
    out = []
    bar = st.progress(0.0, text="Fetching news…") if show_progress and pairs else None
    for i, (name, ticker, badge) in enumerate(pairs, start=1):
        try:
            items = fin.fetch_stock_news(name, ticker, limit=per_stock)
        except Exception:
            items = []
        out.append((name, badge, items))
        if bar:
            bar.progress(i / len(pairs), text=f"Fetching news… {i}/{len(pairs)}")
    if bar:
        bar.empty()
    return out


def render_news_page():
    st.title("📰 News")
    st.caption(
        "Headlines for every stock across your folios — company news, orders, "
        "results and regulatory updates. Cached ~6 hours; click any headline "
        "to open the full article."
    )

    if not _news_available():
        _news_unavailable_notice()
        return

    if not all_sc:
        st.info("Add a folio first — news is built from your holdings.")
        return

    # Map each stock to the folios that hold it
    stock_map: dict[str, dict] = {}
    for _s in all_sc:
        try:
            h = db.get_holdings(_s["id"])
        except Exception:
            continue
        for _, row in h.iterrows():
            tk = str(row["ticker"]).strip().upper()
            if tk == db.RESIDUAL_TICKER:      # liquid sweep fund — no news value
                continue
            key = str(row["scrip_name"]).strip()
            e = stock_map.setdefault(key, {"ticker": tk, "folios": set()})
            e["folios"].add(_s["name"])

    if not stock_map:
        st.info("No holdings yet — add stocks to a folio to see news here.")
        return

    folio_names = sorted({f for v in stock_map.values() for f in v["folios"]})
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        pick = st.selectbox("Folio", ["All folios"] + folio_names, key="news_folio")
    with c2:
        per_stock = st.selectbox("Headlines per stock", [3, 5, 8], index=0,
                                 key="news_per_stock")
    with c3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh", key="news_refresh",
                     help="Clear the 6-hour cache and pull fresh headlines"):
            _clear_news_cache()
            st.rerun()

    pairs = [
        (name, v["ticker"], ", ".join(sorted(v["folios"])))
        for name, v in sorted(stock_map.items())
        if pick == "All folios" or pick in v["folios"]
    ]

    st.caption(f"{len(pairs)} stock(s) · first load takes a few seconds, then it's cached.")
    st.markdown("---")

    blocks = _collect_news(pairs, per_stock)
    total = sum(len(items) for _, _, items in blocks)
    if total == 0:
        st.warning("No headlines found. Google News may be rate-limiting — "
                   "try **🔄 Refresh** in a minute.")
        return

    for name, badge, items in blocks:
        _news_block(name, items, badge)


def _render_folio_news(sc: dict, sc_id: int, holdings: pd.DataFrame):
    """News panel inside a folio, scoped to that folio's holdings."""
    with st.container(border=True):
        if not _news_available():
            _news_unavailable_notice()
            return

        top, right = st.columns([3, 1])
        with top:
            st.markdown(f"**Latest news for {sc['name']} holdings**")
        with right:
            if st.button("🔄 Refresh", key=f"news_ref_{sc_id}",
                         use_container_width=True):
                _clear_news_cache()
                st.rerun()

        pairs = [
            (str(r["scrip_name"]).strip(), str(r["ticker"]).strip().upper(), "")
            for _, r in holdings.iterrows()
            if str(r["ticker"]).strip().upper() != db.RESIDUAL_TICKER
        ]
        if not pairs:
            st.info("No holdings to fetch news for.")
            return

        st.caption(f"{len(pairs)} stock(s) · cached ~6 hours")
        for name, _, items in _collect_news(pairs, 3):
            _news_block(name, items)


# ── Weekly Subscriber Update ────────────────────────────────────────────────

CHANGE_ORDER = {"NEW ENTRY": 0, "ADD": 1, "TRIM": 2, "EXIT": 3}
CHANGE_ICON = {"NEW ENTRY": "🟢", "ADD": "➕", "TRIM": "➖", "EXIT": "🔴"}


def _week_bounds(d: date) -> tuple[date, date]:
    start = d - timedelta(days=d.weekday())          # Monday
    return start, start + timedelta(days=6)          # Sunday


def _updates_available() -> bool:
    return hasattr(db, "get_changes_between")


def classify_changes(df: pd.DataFrame) -> pd.DataFrame:
    """Label each trade NEW ENTRY / ADD / TRIM / EXIT for the subscriber note.

    NEW ENTRY — first buy of a holding whose buy date falls on that trade
    EXIT      — sell that closed the holding (inactive, exit date = trade date)
    ADD/TRIM  — everything else
    """
    if df.empty:
        return df.assign(Change=[])
    df = df.copy()
    first_buy = (df[df["action"] == "BUY"].sort_values("id")
                 .groupby("holding_id")["id"].first().to_dict())

    def label(r):
        act = str(r["action"]).upper()
        tdate = str(r["transaction_date"])[:10]
        if act == "SELL":
            if (r["is_active"] == 0 or str(r["is_active"]) == "0") and \
                    str(r["exit_date"] or "")[:10] == tdate:
                return "EXIT"
            return "TRIM"
        if str(r["buy_date"] or "")[:10] == tdate and first_buy.get(r["holding_id"]) == r["id"]:
            return "NEW ENTRY"
        return "ADD"

    df["Change"] = df.apply(label, axis=1)
    return df


def _money(v) -> str:
    try:
        return f"₹{float(v):,.2f}"
    except (TypeError, ValueError):
        return str(v)


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def change_label(change: str, group: str) -> str:
    """App-call wording for trade types: a trim is partial profit booking."""
    if (group or "").strip().lower() == APP_GROUP:
        return {"TRIM": "PARTIAL PROFIT BOOKING", "EXIT": "EXIT (SELL)"}.get(change, change)
    return change


def describe_call_change(r) -> str:
    """'CALL CHANGE — Kross: BUY → HOLD' style line for a call_change_log row."""
    name = r.get("scrip_name") or r.get("ticker") or ""
    f, old, new = r["field"], str(r["old_value"] or ""), str(r["new_value"] or "")
    if f == "call_status":
        return f"**CALL CHANGE** — {name}: {old or '—'} → **{new}**"
    if f == "star_rating":
        return (f"**RATING CHANGE** — {name}: {stars_str(old)} → "
                f"**{stars_str(new)}**")
    if f == "target_price":
        if _num(old) <= 0:
            return f"**TARGET SET** — {name}: **{_money(new)}**"
        if _num(new) <= 0:
            return f"**TARGET REMOVED** — {name} (was {_money(old)})"
        return f"**TARGET REVISED** — {name}: {_money(old)} → **{_money(new)}**"
    if f == "stop_loss":
        if _num(old) <= 0:
            return f"**STOP-LOSS SET** — {name}: **{_money(new)}**"
        if _num(new) <= 0:
            return f"**STOP-LOSS REMOVED** — {name} (was {_money(old)})"
        return f"**STOP-LOSS REVISED** — {name}: {_money(old)} → **{_money(new)}**"
    if f == "weightage":
        return f"**WEIGHT CHANGE** — {name}: {_num(old):g}% → **{_num(new):g}%**"
    return f"**RECLASSIFIED** — {name}: {old or 'unclassified'} → **{new}**"


def build_update_text(week_start: date, week_end: date, commentary: str,
                      changes: pd.DataFrame, notes: pd.DataFrame,
                      groups: list[str],
                      call_changes: pd.DataFrame | None = None) -> str:
    """Subscriber-ready weekly note in plain markdown."""
    if call_changes is None:
        call_changes = pd.DataFrame()
    lines = [f"# Weekly Portfolio Update",
             f"**{week_start.strftime('%d %b')} – {week_end.strftime('%d %b %Y')}**", ""]
    if commentary.strip():
        lines += [commentary.strip(), ""]

    any_change = False
    for grp in groups:
        g_ch = changes[changes["group_name"] == grp] if not changes.empty else changes
        g_nt = notes[notes["group_name"] == grp] if not notes.empty else notes
        g_cc = (call_changes[call_changes["group_name"] == grp]
                if not call_changes.empty else call_changes)
        if g_ch.empty and g_nt.empty and g_cc.empty:
            continue
        any_change = True
        lines += [f"## {grp}", ""]
        folios = sorted(set(g_ch["folio"].tolist() if not g_ch.empty else []) |
                        set(g_nt["folio"].tolist() if not g_nt.empty else []) |
                        set(g_cc["folio"].tolist() if not g_cc.empty else []))
        for folio in folios:
            lines += [f"### {folio}", ""]
            fc = g_ch[g_ch["folio"] == folio] if not g_ch.empty else g_ch
            if not fc.empty:
                fc = fc.assign(_o=fc["Change"].map(CHANGE_ORDER)).sort_values(
                    ["_o", "transaction_date"])
                for _, r in fc.iterrows():
                    name = r["scrip_name"] or r["ticker"]
                    line = f"**{change_label(r['Change'], grp)}** — {name}"
                    if r["price"]:
                        line += f" @ ₹{float(r['price']):,.2f}"
                    if r["Change"] in ("NEW ENTRY", "ADD") and r["weightage"]:
                        line += f" (weight {float(r['weightage']):.1f}%)"
                    elif r["Change"] == "TRIM" and r["weightage"]:
                        line += f" (remaining weight {float(r['weightage']):.1f}%)"
                    # App calls carry type + confidence
                    tags = []
                    if str(r.get("call_type") or "").strip():
                        tags.append(str(r["call_type"]))
                    if _safe_int(r.get("star_rating")) > 0 and r["Change"] == "NEW ENTRY":
                        tags.append(stars_str(r["star_rating"]))
                    if tags and r["Change"] == "NEW ENTRY":
                        line += f" · {' · '.join(tags)}"
                    lines.append("- " + line)
                    if str(r["rationale"]).strip():
                        lines.append(f"  - *Rationale:* {str(r['rationale']).strip()}")
            fcc = g_cc[g_cc["folio"] == folio] if not g_cc.empty else g_cc
            for _, r in fcc.iterrows():
                lines.append("- " + describe_call_change(r))
                if str(r["rationale"]).strip():
                    lines.append(f"  - *Rationale:* {str(r['rationale']).strip()}")
            fn = g_nt[g_nt["folio"] == folio] if not g_nt.empty else g_nt
            for _, n in fn.iterrows():
                lines.append(f"- **UPDATE** — {n['change_text']}")
                if str(n["rationale"]).strip():
                    lines.append(f"  - *Rationale:* {str(n['rationale']).strip()}")
            lines.append("")

    if not any_change:
        lines += ["No changes were made to the portfolios this week.", ""]
    return "\n".join(lines).rstrip() + "\n"


def render_weekly_update():
    st.title("📣 Weekly Update")
    st.caption("Every change made to your Smallcase and App portfolios this week, "
               "with room to note the rationale as you go — so the subscriber "
               "update is ready to send at week's end.")

    if not _updates_available():
        st.error("📣 Weekly Update module not loaded yet.")
        st.markdown("The app is running a cached copy of `database.py`. It clears "
                    "once Streamlit Cloud finishes rebuilding — if it persists, "
                    "open **Manage app → ⋮ → Reboot app**.")
        return

    # ── Week + scope ────────────────────────────────────────────────────────
    today = date.today()
    weeks = []
    for back in range(0, 12):
        ws, we = _week_bounds(today - timedelta(weeks=back))
        tag = " (this week)" if back == 0 else " (last week)" if back == 1 else ""
        weeks.append((ws, we, f"{ws.strftime('%d %b')} – {we.strftime('%d %b %Y')}{tag}"))

    all_groups = sorted({(s.get("group_name") or "").strip() for s in all_sc
                         if (s.get("group_name") or "").strip()})
    default_groups = [g for g in all_groups
                      if "smallcase" in g.lower() or "app" in g.lower()] or all_groups

    c1, c2, c3 = st.columns([2, 3, 1])
    with c1:
        wi = st.selectbox("Week", range(len(weeks)), format_func=lambda i: weeks[i][2],
                          key="wu_week")
    with c2:
        groups = st.multiselect("Groups", all_groups, default=default_groups, key="wu_groups")
    with c3:
        st.markdown("<br>", unsafe_allow_html=True)
        show_liq = st.toggle("LIQUIDCASE", value=False, key="wu_liq",
                             help="Include the automatic cash-sweep adjustments")

    ws, we, _ = weeks[wi]
    wkey = period_key("weekly", ws)
    s, e = ws.strftime("%Y-%m-%d"), we.strftime("%Y-%m-%d")

    try:
        changes = db.get_changes_between(s, e)
        notes = db.get_portfolio_notes(s, e)
        call_changes = (db.get_call_changes_between(s, e)
                        if hasattr(db, "get_call_changes_between") else pd.DataFrame())
    except Exception as ex:
        st.error(f"Could not load changes: {ex}")
        return
    if not call_changes.empty:
        call_changes = call_changes[call_changes["group_name"].isin(groups)]
        # First-time classification (blank → Investment, unrated → 5★) is
        # setup, not news: keep it in call history but out of the update.
        first_set = (call_changes["field"].isin(["call_type", "star_rating"]) &
                     call_changes["old_value"].astype(str).str.strip().isin(["", "0"]))
        # Automatic status flips (Reduce → Partial Profit Booking, Exit → Sell)
        # are already told by the trade line itself.
        auto = (call_changes["is_auto"].astype(int) == 1) if "is_auto" in call_changes \
            else False
        call_changes = call_changes[~(first_set | auto)]

    if not changes.empty:
        changes = changes[changes["group_name"].isin(groups)]
        if not show_liq:
            changes = changes[changes["ticker"].str.upper() != db.RESIDUAL_TICKER]
        changes = classify_changes(changes)
    if not notes.empty:
        notes = notes[notes["group_name"].isin(groups)]

    # ── Summary ─────────────────────────────────────────────────────────────
    n_new = int((changes["Change"] == "NEW ENTRY").sum()) if not changes.empty else 0
    n_exit = int((changes["Change"] == "EXIT").sum()) if not changes.empty else 0
    n_adj = int(changes["Change"].isin(["ADD", "TRIM"]).sum()) if not changes.empty else 0
    missing = 0
    if not changes.empty:
        missing += int((changes["rationale"].astype(str).str.strip() == "").sum())
    if not notes.empty:
        missing += int((notes["rationale"].astype(str).str.strip() == "").sum())
    if not call_changes.empty:
        missing += int((call_changes["rationale"].astype(str).str.strip() == "").sum())

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        metric_card("New Entries", str(n_new), "profit" if n_new else "neutral")
    with m2:
        metric_card("Exits", str(n_exit), "loss" if n_exit else "neutral")
    with m3:
        metric_card("Adds / Trims", str(n_adj))
    with m4:
        metric_card("Rationale Missing", str(missing), "loss" if missing else "profit")

    st.markdown("---")

    # ── Changes, folio by folio, with editable rationale ───────────────────
    st.subheader("Changes this week")
    if changes.empty and notes.empty:
        st.info("No changes recorded for these groups in the selected week. Trades "
                "made through Add Stock, Add More, Reduce and Exit appear here "
                "automatically; use **➕ Add a manual update** for anything else.")

    for grp in groups:
        g_ch = changes[changes["group_name"] == grp] if not changes.empty else changes
        if g_ch.empty:
            continue
        st.markdown(f"#### 📂 {grp}")
        for folio in sorted(g_ch["folio"].unique()):
            fc = g_ch[g_ch["folio"] == folio].copy()
            fc = fc.assign(_o=fc["Change"].map(CHANGE_ORDER)).sort_values(
                ["_o", "transaction_date", "id"])
            view = pd.DataFrame({
                "ID": fc["id"].astype(int),
                "Date": fc["transaction_date"].astype(str).str[:10],
                "Change": [f"{CHANGE_ICON[c]} {change_label(c, grp)}" for c in fc["Change"]],
                "Stock": fc["scrip_name"].fillna(fc["ticker"]),
                "Units": fc["units"].astype(float),
                "Price": fc["price"].astype(float),
                "Weight %": fc["weightage"].fillna(0).astype(float),
                "Rationale": fc["rationale"].fillna("").astype(str),
            })
            st.markdown(f"**{folio}**")
            edited = st.data_editor(
                view, hide_index=True, width="stretch", num_rows="fixed",
                key=f"wu_ed_{wkey}_{folio}",
                column_config={
                    "ID": None,
                    "Date": st.column_config.TextColumn(disabled=True, width="small"),
                    "Change": st.column_config.TextColumn(disabled=True, width="small"),
                    "Stock": st.column_config.TextColumn(disabled=True, width="medium"),
                    "Units": st.column_config.NumberColumn(disabled=True, format="%.2f"),
                    "Price": st.column_config.NumberColumn(disabled=True, format="₹%.2f"),
                    "Weight %": st.column_config.NumberColumn(
                        disabled=True, format="%.1f%%",
                        help="Current weight of the holding"),
                    "Rationale": st.column_config.TextColumn(
                        "Rationale ✏️", width="large",
                        help="Why this change was made — goes into the subscriber note"),
                },
            )
            before = dict(zip(view["ID"], view["Rationale"]))
            dirty = {int(i): str(r) for i, r in zip(edited["ID"], edited["Rationale"])
                     if str(r) != str(before.get(i, ""))}
            if st.button(f"💾 Save rationale{f' ({len(dirty)})' if dirty else ''}",
                         key=f"wu_save_{wkey}_{folio}", disabled=not dirty):
                for tid, txt in dirty.items():
                    db.set_transaction_rationale(tid, txt.strip())
                st.success(f"Saved {len(dirty)} rationale(s) for {folio}.")
                st.rerun()

    # ── App call changes (Buy/Hold/Sell, rating, type) ──────────────────────
    if not call_changes.empty:
        st.markdown("---")
        st.subheader("Call changes")
        st.caption("Buy / Hold / Sell, star-rating and type changes made in the "
                   "Call Book this week.")
        for folio in sorted(call_changes["folio"].unique()):
            fcc = call_changes[call_changes["folio"] == folio]
            cview = pd.DataFrame({
                "ID": fcc["id"].astype(int).values,
                "Date": fcc["changed_on"].astype(str).str[:10].values,
                "Change": [describe_call_change(r).replace("**", "")
                           for _, r in fcc.iterrows()],
                "Rationale": fcc["rationale"].fillna("").astype(str).values,
            })
            st.markdown(f"**{folio}**")
            ced = st.data_editor(
                cview, hide_index=True, width="stretch", num_rows="fixed",
                key=f"wu_cc_{wkey}_{folio}",
                column_config={
                    "ID": None,
                    "Date": st.column_config.TextColumn(disabled=True, width="small"),
                    "Change": st.column_config.TextColumn(disabled=True, width="large"),
                    "Rationale": st.column_config.TextColumn("Rationale ✏️", width="large"),
                })
            cbefore = dict(zip(cview["ID"], cview["Rationale"]))
            cdirty = {int(i): str(r) for i, r in zip(ced["ID"], ced["Rationale"])
                      if str(r) != str(cbefore.get(i, ""))}
            if st.button(f"💾 Save rationale{f' ({len(cdirty)})' if cdirty else ''}",
                         key=f"wu_cc_save_{wkey}_{folio}", disabled=not cdirty):
                for cid_, txt in cdirty.items():
                    db.set_call_change_rationale(cid_, txt.strip())
                st.rerun()

    # ── Manual updates (changes that aren't trades) ────────────────────────
    st.markdown("---")
    st.subheader("Manual updates")
    st.caption("For changes that don't create a trade — a weight tweak, a stop-loss "
               "revision, a stock placed on watch.")

    scope_folios = [x for x in all_sc if (x.get("group_name") or "").strip() in groups]
    with st.expander("➕ Add a manual update", expanded=False):
        if not scope_folios:
            st.info("No folios in the selected groups.")
        else:
            with st.form("wu_note_form"):
                n1, n2 = st.columns([2, 1])
                with n1:
                    nf = st.selectbox("Folio", [x["name"] for x in scope_folios])
                with n2:
                    default_d = today if ws <= today <= we else we
                    nd = st.date_input("Date", value=default_d, min_value=ws, max_value=we)
                ntext = st.text_input("What changed *",
                                      placeholder="e.g. Raised weight in Shilpa Medicare from 6% to 9%")
                nrat = st.text_area("Rationale", height=80)
                if st.form_submit_button("Add update", type="primary"):
                    if not ntext.strip():
                        st.error("Describe what changed.")
                    else:
                        sid = next(x["id"] for x in scope_folios if x["name"] == nf)
                        db.add_portfolio_note(sid, nd.strftime("%Y-%m-%d"),
                                              ntext.strip(), nrat.strip())
                        st.success("Added.")
                        st.rerun()

    if not notes.empty:
        for _, n in notes.iterrows():
            with st.container(border=True):
                h1, h2 = st.columns([5, 1])
                with h1:
                    st.markdown(f"**{n['folio']}** · {str(n['note_date'])[:10]} — "
                                f"{n['change_text']}")
                with h2:
                    if st.button("🗑️", key=f"wu_ndel_{n['id']}", help="Delete this update"):
                        db.delete_portfolio_note(int(n["id"]))
                        st.rerun()
                new_r = st.text_area("Rationale", value=n["rationale"] or "",
                                     key=f"wu_nrat_{n['id']}", height=68,
                                     label_visibility="collapsed",
                                     placeholder="Rationale…")
                if new_r != (n["rationale"] or ""):
                    if st.button("💾 Save", key=f"wu_nsave_{n['id']}"):
                        db.update_portfolio_note(int(n["id"]), rationale=new_r.strip())
                        st.rerun()

    # ── Week commentary ─────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Market commentary")
    saved_c = db.get_weekly_commentary(wkey)
    comm = st.text_area("Opening note for subscribers (optional)", value=saved_c,
                        height=120, key=f"wu_comm_{wkey}",
                        placeholder="e.g. Markets consolidated this week; we used the "
                                    "dip to add to quality mid-caps…")
    if comm != saved_c:
        if st.button("💾 Save commentary", key=f"wu_comm_save_{wkey}"):
            db.save_weekly_commentary(wkey, comm.strip())
            st.success("Saved.")
            st.rerun()

    # ── Draft ───────────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📝 Subscriber update — draft")
    if missing:
        st.warning(f"⚠️ {missing} change(s) have no rationale yet — they'll go out "
                   f"without an explanation.")
    text = build_update_text(ws, we, saved_c, changes, notes, groups, call_changes)
    with st.container(border=True):
        st.markdown(text)
    st.caption("Plain-text version — select all and copy, or download:")
    st.code(text, language="markdown")
    st.download_button("⬇️ Download update (.md)", data=text.encode("utf-8"),
                       file_name=f"weekly_update_{s}.md", mime="text/markdown",
                       key=f"wu_dl_{wkey}")


# ── Advisory Clients ────────────────────────────────────────────────────────

def _clients_available() -> bool:
    """Guard against Streamlit Cloud serving a database.py from before the
    client tables existed (same stale-module race as the news feature)."""
    return hasattr(db, "get_all_clients")


def build_client_table(holdings: pd.DataFrame) -> pd.DataFrame:
    """Priced holdings table for one client."""
    if holdings.empty:
        return pd.DataFrame()

    live = fin.fetch_live_data(holdings["ticker"].tolist())
    rows = []
    for _, h in holdings.iterrows():
        ld = live.get(h["ticker"], fin._empty_quote())
        cur_price = ld["current_price"] if ld["current_price"] > 0 else h["buy_price"]
        units, bp = float(h["units"]), float(h["buy_price"])
        invested = round(units * bp, 2)
        mkt = round(units * cur_price, 2)
        pnl = round(mkt - invested, 2)
        rows.append({
            "ID": h["id"],
            "Scrip Name": h["scrip_name"],
            "Ticker": h["ticker"],
            "Units": units,
            "Buy Price": bp,
            "Current Price": cur_price,
            "Invested": invested,
            "Market Value": mkt,
            "P/L": pnl,
            "P/L %": round(pnl / invested * 100, 2) if invested > 0 else 0.0,
            "% Chg": ld["pct_change"],
            "Buy Date": h["buy_date"] or "",
        })
    return pd.DataFrame(rows)


LTCG_DAYS = 365   # listed equity held beyond 12 months is long-term


def _fin_year(date_str: str) -> str:
    """Indian financial year label (Apr–Mar) for a date string."""
    try:
        d = datetime.strptime(str(date_str)[:10], "%Y-%m-%d").date()
    except Exception:
        return "—"
    y = d.year if d.month >= 4 else d.year - 1
    return f"FY {y}-{str(y + 1)[-2:]}"


def build_realized_table(realized: pd.DataFrame) -> pd.DataFrame:
    """Realized ledger with P/L, holding period and STCG/LTCG classification."""
    if realized.empty:
        return pd.DataFrame()

    rows = []
    for _, r in realized.iterrows():
        units = float(r["units"] or 0)
        bp, sp = float(r["buy_price"] or 0), float(r["sell_price"] or 0)
        charges = float(r.get("charges") or 0)
        buy_val = round(units * bp, 2)
        sell_val = round(units * sp, 2)
        pnl = round(sell_val - buy_val - charges, 2)

        days = None
        try:
            bd = datetime.strptime(str(r["buy_date"])[:10], "%Y-%m-%d").date()
            sd = datetime.strptime(str(r["sell_date"])[:10], "%Y-%m-%d").date()
            days = (sd - bd).days
        except Exception:
            pass

        rows.append({
            "ID": r["id"],
            "Scrip Name": r["scrip_name"],
            "Ticker": r.get("ticker") or "",
            "Units": units,
            "Buy Price": bp,
            "Sell Price": sp,
            "Buy Value": buy_val,
            "Sell Value": sell_val,
            "Charges": charges,
            "Realized P/L": pnl,
            "Return %": round(pnl / buy_val * 100, 2) if buy_val > 0 else 0.0,
            "Buy Date": str(r["buy_date"] or "")[:10],
            "Sell Date": str(r["sell_date"] or "")[:10],
            "Days Held": days if days is not None else "",
            "Type": ("LTCG" if days is not None and days > LTCG_DAYS
                     else "STCG" if days is not None else "—"),
            "FY": _fin_year(r["sell_date"]),
        })
    return pd.DataFrame(rows)


def _realized_summary(rt: pd.DataFrame) -> dict:
    if rt.empty:
        return {"total": 0.0, "stcg": 0.0, "ltcg": 0.0, "count": 0,
                "charges": 0.0, "sell_value": 0.0}
    return {
        "total": float(rt["Realized P/L"].sum()),
        "stcg": float(rt[rt["Type"] == "STCG"]["Realized P/L"].sum()),
        "ltcg": float(rt[rt["Type"] == "LTCG"]["Realized P/L"].sum()),
        "count": len(rt),
        "charges": float(rt["Charges"].sum()),
        "sell_value": float(rt["Sell Value"].sum()),
    }


def _client_totals(client: dict) -> dict:
    """Mandate / invested / market value / P-L / idle cash for one client."""
    h = db.get_client_holdings(client["id"])
    t = build_client_table(h)
    invested = float(t["Invested"].sum()) if not t.empty else 0.0
    mkt = float(t["Market Value"].sum()) if not t.empty else 0.0
    mandate = float(client.get("mandate_amount") or 0)
    pnl = mkt - invested

    try:
        rt = build_realized_table(db.get_client_realized(client["id"]))
    except Exception:
        rt = pd.DataFrame()
    rs = _realized_summary(rt)

    total_pnl = pnl + rs["total"]
    return {
        "table": t,
        "realized_table": rt,
        "realized": rs,
        "mandate": mandate,
        "invested": invested,
        "market_value": mkt,
        "pnl": pnl,
        "pnl_pct": round(pnl / invested * 100, 2) if invested > 0 else 0.0,
        "realized_pl": rs["total"],
        "total_pnl": total_pnl,
        "idle_cash": mandate - invested,
        "deployed_pct": round(invested / mandate * 100, 2) if mandate > 0 else 0.0,
        "stocks": 0 if t.empty else len(t),
    }


def build_client_excel(client: dict, table: pd.DataFrame, totals: dict) -> bytes | None:
    """Professional single-sheet client statement."""
    try:
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except Exception:
        return None

    cols = ["Scrip Name", "Ticker", "Units", "Buy Price", "Current Price",
            "Invested", "Market Value", "P/L", "P/L %"]
    cols = [c for c in cols if c in table.columns]
    df = table[cols].copy() if not table.empty else pd.DataFrame(columns=cols)

    rs = totals.get("realized") or {"total": 0.0, "stcg": 0.0, "ltcg": 0.0}
    summary = {
        "Mandated Amount": round(totals["mandate"], 2),
        "Amount Invested": round(totals["invested"], 2),
        "Un-deployed Cash": round(totals["idle_cash"], 2),
        "Deployed %": round(totals["deployed_pct"], 2),
        "Current Market Value": round(totals["market_value"], 2),
        "Unrealised P/L": round(totals["pnl"], 2),
        "Return %": round(totals["pnl_pct"], 2),
        "Realized P/L": round(rs["total"], 2),
        "  of which STCG": round(rs["stcg"], 2),
        "  of which LTCG": round(rs["ltcg"], 2),
        "Total P/L": round(totals.get("total_pnl", totals["pnl"]), 2),
        "No. of Stocks": totals["stocks"],
    }

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        start = len(summary) + 4
        df.to_excel(writer, index=False, sheet_name="Statement", startrow=start)
        ws = writer.sheets["Statement"]

        ws.cell(row=1, column=1, value=f"{client['name']} — Portfolio Statement").font = \
            Font(bold=True, size=14, color="B8860B")
        sub = f"As on {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
        if client.get("code"):
            sub = f"Client Code: {client['code']}   |   " + sub
        ws.cell(row=2, column=1, value=sub).font = Font(size=9, italic=True, color="808080")

        for i, (k, v) in enumerate(summary.items()):
            r = 4 + i
            ws.cell(row=r, column=1, value=k).font = Font(bold=True)
            c = ws.cell(row=r, column=2, value=v)
            c.number_format = '0.00"%"' if "%" in k else '#,##0.00'

        hdr = start + 1
        fill = PatternFill("solid", fgColor="1F3864")
        for ci in range(1, len(cols) + 1):
            cell = ws.cell(row=hdr, column=ci)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        money, pct = '#,##0.00', '0.00"%"'
        fmts = {"Units": '#,##0.00', "Buy Price": money, "Current Price": money,
                "Invested": money, "Market Value": money, "P/L": money, "P/L %": pct}
        for ci, name in enumerate(cols, start=1):
            for r in range(hdr + 1, hdr + 1 + len(df)):
                cell = ws.cell(row=r, column=ci)
                if name in fmts:
                    cell.number_format = fmts[name]
                if name in ("P/L", "P/L %") and isinstance(cell.value, (int, float)):
                    cell.font = Font(color="008000" if cell.value >= 0 else "CC0000")

        if len(df):
            tot = hdr + len(df) + 1
            ws.cell(row=tot, column=1, value="TOTAL").font = Font(bold=True)
            for ci, name in enumerate(cols, start=1):
                if name in ("Invested", "Market Value", "P/L"):
                    L = get_column_letter(ci)
                    c = ws.cell(row=tot, column=ci,
                                value=f"=SUM({L}{hdr+1}:{L}{hdr+len(df)})")
                    c.font = Font(bold=True)
                    c.number_format = money

        for ci, name in enumerate(cols, start=1):
            longest = max([len(str(name))] +
                          [len(str(v)) for v in (df[name].tolist() if len(df) else [])] or [10])
            ws.column_dimensions[get_column_letter(ci)].width = min(max(longest + 2, 12), 34)
        ws.column_dimensions["A"].width = max(ws.column_dimensions["A"].width or 12, 22)
        ws.freeze_panes = ws.cell(row=hdr + 1, column=1)

        # ── Realized gains sheet ────────────────────────────────────────────
        rt = totals.get("realized_table")
        if rt is not None and not rt.empty:
            rcols = ["Scrip Name", "Ticker", "Units", "Buy Price", "Sell Price",
                     "Buy Value", "Sell Value", "Charges", "Realized P/L",
                     "Return %", "Buy Date", "Sell Date", "Days Held", "Type", "FY"]
            rcols = [c for c in rcols if c in rt.columns]
            rdf = rt[rcols].copy()
            rdf.to_excel(writer, index=False, sheet_name="Realized Gains", startrow=2)
            ws2 = writer.sheets["Realized Gains"]
            ws2.cell(row=1, column=1,
                     value=f"{client['name']} — Realized Gains").font = \
                Font(bold=True, size=13, color="B8860B")

            for ci in range(1, len(rcols) + 1):
                cell = ws2.cell(row=3, column=ci)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = fill
                cell.alignment = Alignment(horizontal="center", wrap_text=True)

            rfmt = {"Units": '#,##0.00', "Buy Price": money, "Sell Price": money,
                    "Buy Value": money, "Sell Value": money, "Charges": money,
                    "Realized P/L": money, "Return %": pct}
            for ci, name in enumerate(rcols, start=1):
                for r in range(4, 4 + len(rdf)):
                    cell = ws2.cell(row=r, column=ci)
                    if name in rfmt:
                        cell.number_format = rfmt[name]
                    if name in ("Realized P/L", "Return %") and isinstance(cell.value, (int, float)):
                        cell.font = Font(color="008000" if cell.value >= 0 else "CC0000")

            trow = 4 + len(rdf)
            ws2.cell(row=trow, column=1, value="TOTAL").font = Font(bold=True)
            for ci, name in enumerate(rcols, start=1):
                if name in ("Buy Value", "Sell Value", "Charges", "Realized P/L"):
                    L = get_column_letter(ci)
                    c = ws2.cell(row=trow, column=ci,
                                 value=f"=SUM({L}4:{L}{3+len(rdf)})")
                    c.font = Font(bold=True)
                    c.number_format = money

            for ci, name in enumerate(rcols, start=1):
                longest = max([len(str(name))] + [len(str(v)) for v in rdf[name].tolist()])
                ws2.column_dimensions[get_column_letter(ci)].width = min(max(longest + 2, 11), 30)
            ws2.freeze_panes = ws2.cell(row=4, column=1)

    buf.seek(0)
    return buf.getvalue()


def render_clients():
    st.title("👥 Advisory Clients")
    st.caption(f"Client mandates, deployment and live valuation · "
               f"{datetime.now().strftime('%d %b %Y, %I:%M %p')}")

    if not _clients_available():
        st.error("👥 Client module not loaded yet.")
        st.markdown(
            "The app is running a cached copy of `database.py` from before the "
            "client tables were added. It clears once Streamlit Cloud finishes "
            "rebuilding — usually a minute or two after a deploy.\n\n"
            "If it persists, open **Manage app → ⋮ → Reboot app**."
        )
        return

    try:
        clients = db.get_all_clients()
    except Exception as e:
        st.error(f"Could not load clients: {e}")
        return

    # ── Add a client ────────────────────────────────────────────────────────
    with st.expander("➕ Add Client", expanded=not clients):
        with st.form("add_client_form"):
            a1, a2, a3 = st.columns([3, 1, 2])
            with a1:
                cname = st.text_input("Client Name *", placeholder="e.g. Bajaj Hemant Vasudev (HUF)")
            with a2:
                ccode = st.text_input("Client Code", placeholder="R27072")
            with a3:
                cmandate = st.number_input("Mandated Amount (₹)", min_value=0.0,
                                           step=50000.0, value=0.0)
            cnotes = st.text_input("Notes", placeholder="Optional — strategy, mandate terms, etc.")
            if st.form_submit_button("Add Client", type="primary"):
                if not cname.strip():
                    st.error("Client name is required.")
                else:
                    db.add_client(cname.strip(), cmandate, ccode.strip(), cnotes.strip())
                    st.success(f"Added client: {cname.strip()}")
                    st.rerun()

    if not clients:
        st.info("No clients yet — add your first client above.")
        return

    # ── Aggregate across all clients ────────────────────────────────────────
    all_tot = {c["id"]: _client_totals(c) for c in clients}
    g_mandate = sum(t["mandate"] for t in all_tot.values())
    g_invested = sum(t["invested"] for t in all_tot.values())
    g_mkt = sum(t["market_value"] for t in all_tot.values())
    g_pnl = g_mkt - g_invested
    g_pct = round(g_pnl / g_invested * 100, 2) if g_invested > 0 else 0.0
    g_real = sum(t["realized_pl"] for t in all_tot.values())

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    with m1:
        metric_card("Total Mandate", format_inr(g_mandate))
    with m2:
        metric_card("Deployed", format_inr(g_invested))
    with m3:
        metric_card("Market Value", format_inr(g_mkt),
                    "profit" if g_mkt >= g_invested else "loss")
    with m4:
        metric_card("Unrealised P/L", f"{format_inr(g_pnl)} ({g_pct:+.2f}%)",
                    "profit" if g_pnl >= 0 else "loss")
    with m5:
        metric_card("Realized P/L", format_inr(g_real),
                    "profit" if g_real >= 0 else "loss")
    with m6:
        metric_card("Un-deployed Cash", format_inr(g_mandate - g_invested),
                    "neutral" if g_mandate >= g_invested else "loss")

    st.markdown("---")

    names = [c["name"] for c in clients]
    view = st.selectbox("View", ["📋 All Clients"] + names, key="client_view")

    # ── Roster ──────────────────────────────────────────────────────────────
    if view == "📋 All Clients":
        st.subheader("Client Roster")
        rows = []
        for c in clients:
            t = all_tot[c["id"]]
            rows.append({
                "Client": c["name"],
                "Code": c.get("code") or "—",
                "Mandate": t["mandate"],
                "Invested": t["invested"],
                "Deployed %": t["deployed_pct"],
                "Idle Cash": t["idle_cash"],
                "Market Value": t["market_value"],
                "Unrealised P/L": t["pnl"],
                "P/L %": t["pnl_pct"],
                "Realized P/L": t["realized_pl"],
                "Total P/L": t["total_pnl"],
                "Stocks": t["stocks"],
            })
        rdf = pd.DataFrame(rows)
        st.dataframe(
            rdf.style
               .map(color_pnl, subset=["Unrealised P/L", "P/L %",
                                       "Realized P/L", "Total P/L"])
               .format({"Mandate": "₹{:,.0f}", "Invested": "₹{:,.0f}",
                        "Idle Cash": "₹{:,.0f}", "Market Value": "₹{:,.0f}",
                        "Unrealised P/L": "₹{:,.0f}", "P/L %": "{:+.2f}%",
                        "Realized P/L": "₹{:,.0f}", "Total P/L": "₹{:,.0f}",
                        "Deployed %": "{:.1f}%"}),
            width="stretch", hide_index=True,
            column_config={
                "Deployed %": st.column_config.ProgressColumn(
                    "Deployed %", min_value=0, max_value=100, format="%.1f%%",
                    help="Share of the mandate actually invested"),
            },
        )

        cc1, cc2 = st.columns(2)
        with cc1:
            st.markdown("**Mandate vs Deployed**")
            fig = go.Figure()
            fig.add_trace(go.Bar(name="Mandate", x=rdf["Client"], y=rdf["Mandate"],
                                 marker_color="#37474f"))
            fig.add_trace(go.Bar(name="Invested", x=rdf["Client"], y=rdf["Invested"],
                                 marker_color="#5c6bc0"))
            fig.add_trace(go.Bar(name="Market Value", x=rdf["Client"], y=rdf["Market Value"],
                                 marker_color="#26a69a"))
            fig.update_layout(**_CHART_LAYOUT, barmode="group", height=330,
                              legend=dict(orientation="h", y=-0.18),
                              yaxis=dict(gridcolor="#2d2d44"))
            st.plotly_chart(fig, use_container_width=True)
        with cc2:
            st.markdown("**Total P/L by Client** (realized + unrealised)")
            d = rdf.sort_values("Total P/L")
            fig = go.Figure(go.Bar(
                x=d["Total P/L"], y=d["Client"], orientation="h",
                marker_color=["#ff5252" if v < 0 else "#00e676" for v in d["Total P/L"]],
                hovertemplate="%{y}<br>₹%{x:,.0f}<extra></extra>"))
            fig.update_layout(**_CHART_LAYOUT, height=330,
                              xaxis=dict(title="P/L (₹)", gridcolor="#2d2d44",
                                         zerolinecolor="#4a4a6a"),
                              yaxis=dict(showgrid=False))
            st.plotly_chart(fig, use_container_width=True)
        return

    # ── Single client detail ────────────────────────────────────────────────
    client = next(c for c in clients if c["name"] == view)
    cid = client["id"]
    t = all_tot[cid]
    table = t["table"]

    _render_client_detail(client, cid, t, table)


def _render_client_detail(client: dict, cid: int, t: dict, table: pd.DataFrame):
    head_l, head_r = st.columns([3, 2])
    with head_l:
        st.subheader(client["name"])
        bits = []
        if client.get("code"):
            bits.append(f"Code **{client['code']}**")
        if client.get("notes"):
            bits.append(client["notes"])
        if bits:
            st.caption(" · ".join(bits))
    with head_r:
        st.markdown("<br>", unsafe_allow_html=True)
        if t["mandate"] > 0:
            pct = min(t["deployed_pct"] / 100, 1.0)
            st.progress(pct, text=f"Deployed {t['deployed_pct']:.1f}% of mandate")

    d1, d2, d3, d4, d5, d6 = st.columns(6)
    with d1:
        metric_card("Mandate", format_inr(t["mandate"]))
    with d2:
        metric_card("Invested", format_inr(t["invested"]))
    with d3:
        metric_card("Market Value", format_inr(t["market_value"]),
                    "profit" if t["market_value"] >= t["invested"] else "loss")
    with d4:
        metric_card("Unrealised P/L", f"{format_inr(t['pnl'])} ({t['pnl_pct']:+.2f}%)",
                    "profit" if t["pnl"] >= 0 else "loss")
    with d5:
        metric_card("Realized P/L", format_inr(t["realized_pl"]),
                    "profit" if t["realized_pl"] >= 0 else "loss")
    with d6:
        metric_card("Idle Cash", format_inr(t["idle_cash"]),
                    "loss" if t["idle_cash"] < 0 else "neutral")

    st.markdown(
        f"<div style='text-align:right;font-size:12.5px;color:#8899a6;"
        f"margin:-4px 0 6px;'>Total P/L (realized + unrealised): "
        f"<b style='color:{'#00e676' if t['total_pnl'] >= 0 else '#ff5252'};'>"
        f"{format_inr(t['total_pnl'])}</b></div>",
        unsafe_allow_html=True)

    if t["idle_cash"] < 0:
        st.warning(f"⚠️ Invested amount exceeds the mandate by "
                   f"{format_inr(abs(t['idle_cash']))}.")

    # ── Action bar ──────────────────────────────────────────────────────────
    pkey = f"cl_panel_{cid}"
    active = st.session_state.get(pkey)

    def _cbtn(label, name, col, help_text):
        with col:
            if st.button(label, key=f"cl_{name}_{cid}", use_container_width=True,
                         type="primary" if active == name else "secondary",
                         help=help_text):
                st.session_state[pkey] = None if active == name else name
                st.rerun()

    b = st.columns(6)
    _cbtn("📤 Upload Holdings", "upload", b[0],
          "Upload the broker's Consolidated Holding sheet to refresh this client's book")
    _cbtn("➕ Add Stock", "add", b[1], "Add a holding for this client")
    _cbtn("💰 Realized Gains", "realized", b[2],
          "Book sales and review realized profit, split STCG / LTCG")
    _cbtn("📥 Copy from Folio", "copy", b[3],
          "Replicate an existing folio's stocks for this client, scaled to the mandate")
    _cbtn("⚙️ Client Settings", "settings", b[4], "Edit mandate, code, notes — or remove the client")
    _cbtn("📄 Statement", "stmt", b[5], "Download a formatted statement")

    if active == "upload":
        _client_upload_holdings(cid, client)
    elif active == "add":
        _client_add_stock(cid)
    elif active == "realized":
        _client_realized_panel(client, cid, t)
    elif active == "copy":
        _client_copy_folio(cid, t)
    elif active == "settings":
        _client_settings(client, cid)
    elif active == "stmt":
        _client_statement(client, table, t)

    # ── Holdings ────────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Holdings")
    if table.empty:
        st.info("No stocks yet — use **➕ Add Stock** or **📥 Copy from Folio** above.")
        return

    show = table.drop(columns=["ID"])
    st.dataframe(
        show.style
            .map(color_pnl, subset=["P/L", "P/L %", "% Chg"])
            .format({"Units": "{:,.2f}", "Buy Price": "₹{:,.2f}",
                     "Current Price": "₹{:,.2f}", "Invested": "₹{:,.0f}",
                     "Market Value": "₹{:,.0f}", "P/L": "₹{:,.0f}",
                     "P/L %": "{:+.2f}%", "% Chg": "{:+.2f}%"}),
        width="stretch", hide_index=True,
        height=min(520, 50 + 35 * len(show)),
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        st.markdown("**Allocation**")
        fig = px.pie(table, names="Scrip Name", values="Market Value", hole=0.45,
                     color_discrete_sequence=px.colors.qualitative.Set3)
        fig.update_traces(textposition="inside", textinfo="percent")
        fig.update_layout(**_CHART_LAYOUT, height=330,
                          legend=dict(font=dict(size=9), orientation="h", y=-0.12))
        st.plotly_chart(fig, use_container_width=True)
    with ch2:
        st.markdown("**P/L by Stock**")
        d = table.sort_values("P/L")
        fig = go.Figure(go.Bar(
            x=d["P/L"], y=d["Scrip Name"], orientation="h",
            marker_color=["#ff5252" if v < 0 else "#00e676" for v in d["P/L"]],
            hovertemplate="%{y}<br>₹%{x:,.0f}<extra></extra>"))
        fig.update_layout(**_CHART_LAYOUT, height=max(280, 26 * len(d)),
                          xaxis=dict(title="P/L (₹)", gridcolor="#2d2d44",
                                     zerolinecolor="#4a4a6a"),
                          yaxis=dict(showgrid=False))
        st.plotly_chart(fig, use_container_width=True)

    # ── Manage individual holdings ──────────────────────────────────────────
    with st.expander("✏️ Edit / Remove Holdings", expanded=False):
        opts = {f"{r['Scrip Name']} ({r['Ticker']})": int(r["ID"])
                for _, r in table.iterrows()}
        sel = st.selectbox("Select holding", list(opts.keys()), key=f"cl_edit_sel_{cid}")
        hid = opts[sel]
        cur_row = table[table["ID"] == hid].iloc[0]
        e1, e2, e3 = st.columns(3)
        with e1:
            n_units = st.number_input("Units", min_value=0.0, step=1.0,
                                      value=float(cur_row["Units"]), key=f"cl_u_{cid}_{hid}")
        with e2:
            n_price = st.number_input("Buy Price (₹)", min_value=0.0, step=0.5,
                                      value=float(cur_row["Buy Price"]), key=f"cl_p_{cid}_{hid}")
        with e3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("💾 Save", key=f"cl_save_{cid}_{hid}", use_container_width=True):
                db.update_client_holding(hid, units=n_units, buy_price=n_price)
                st.success("Updated.")
                st.rerun()
        if st.button("🗑️ Remove this holding", key=f"cl_del_{cid}_{hid}"):
            db.delete_client_holding(hid)
            st.success("Removed.")
            st.rerun()


def _client_add_stock(cid: int):
    with st.container(border=True):
        lk = f"cl_lookup_{cid}"
        l1, l2 = st.columns([3, 1])
        with l1:
            tick = st.text_input("Ticker (e.g. RELIANCE, TCS)", key=f"cl_tk_{cid}")
        with l2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔍 Lookup", key=f"cl_lk_{cid}") and tick.strip():
                m = match_ticker(tick)
                if m["ticker"]:
                    st.session_state[lk] = {"ticker": m["ticker"], "name": m["name"] or m["ticker"]}
                else:
                    st.session_state.pop(lk, None)
                    show_ticker_problem(tick.strip(), m["options"])
        found = st.session_state.get(lk, {})
        if found:
            st.success(f"Found: **{found['name']}** (`{found['ticker']}`)")

        with st.form(f"cl_add_form_{cid}"):
            f1, f2, f3 = st.columns(3)
            with f1:
                nm = st.text_input("Scrip Name", value=found.get("name", ""))
            with f2:
                qty = st.number_input("Quantity", min_value=0.0, step=1.0)
            with f3:
                bp = st.number_input("Buy Price (₹)", min_value=0.0, step=0.5)
            bdate = st.date_input("Buy Date", value=date.today(), key=f"cl_bd_{cid}")
            cl_anyway = st.checkbox("Add even if no live price is found", key=f"cl_anyway_{cid}")
            if st.form_submit_button("Add Holding", type="primary"):
                tk = (tick or found.get("ticker", "")).strip().upper()
                m = match_ticker(tk) if tk else {"ticker": "", "options": []}
                if not tk or qty <= 0 or bp <= 0:
                    st.error("Ticker, quantity and buy price are all required.")
                elif not m["ticker"] and not cl_anyway:
                    show_ticker_problem(tk, m["options"])
                else:
                    tk = m["ticker"] or tk
                    db.add_client_holding(cid, tk, nm.strip() or tk, qty, bp,
                                          bdate.strftime("%Y-%m-%d"))
                    st.session_state.pop(lk, None)
                    st.success(f"Added {tk} — {qty:,.2f} units @ ₹{bp:,.2f}")
                    st.rerun()


def parse_consolidated_holding(file_bytes: bytes) -> pd.DataFrame:
    """Parse a broker 'Consolidated Holding' sheet.

    Expects a header row containing SCRIP and QUANTITY; tolerates the header
    not being on row 1, extra columns, and a trailing GRAND TOTAL row.
    Returns columns: Scrip Name, Quantity, Buy Price, Market Price.
    """
    raw = pd.read_excel(io.BytesIO(file_bytes), header=None, engine="openpyxl")
    if raw.empty:
        raise ValueError("The sheet is empty.")

    def norm(v):
        return re.sub(r"[^a-z%]", "", str(v).lower()) if v is not None else ""

    # Locate the header row
    hdr_idx, cmap = None, {}
    for i in range(min(25, len(raw))):
        cells = {norm(v): j for j, v in enumerate(raw.iloc[i].tolist())}
        if any("scrip" in k or k in ("stock", "security", "name") for k in cells) \
                and any("quantity" in k or k == "qty" for k in cells):
            hdr_idx, cmap = i, cells
            break
    if hdr_idx is None:
        raise ValueError(
            "Could not find a header row with SCRIP and QUANTITY columns. "
            "Is this the Consolidated Holding export?")

    def col(*names):
        for want in names:
            for k, j in cmap.items():
                if k == want:
                    return j
        for want in names:                       # fall back to substring
            for k, j in cmap.items():
                if want in k:
                    return j
        return None

    c_scrip = col("scrip", "stock", "security", "name")
    c_qty = col("quantity", "qty")
    c_buy = col("buyprice", "avgprice", "averageprice", "rate", "cost")
    c_mkt = col("marketprice", "ltp", "closingprice", "currentprice")
    c_bval = col("buyvalue", "investedvalue", "costvalue")

    rows = []
    for _, r in raw.iloc[hdr_idx + 1:].iterrows():
        name = r.iloc[c_scrip] if c_scrip is not None else None
        if name is None or (isinstance(name, float) and pd.isna(name)):
            continue
        name = str(name).strip()
        if not name or re.search(r"grand\s*total|^total\b", name, re.I):
            continue

        def num(idx):
            if idx is None:
                return 0.0
            v = r.iloc[idx]
            if v is None or (isinstance(v, float) and pd.isna(v)):
                return 0.0
            try:
                return float(str(v).replace(",", "").strip())
            except (TypeError, ValueError):
                return 0.0

        qty, buy, mkt = num(c_qty), num(c_buy), num(c_mkt)
        if buy <= 0:                       # derive from buy value when needed
            bval = num(c_bval)
            if bval > 0 and qty > 0:
                buy = round(bval / qty, 4)
        if qty <= 0:
            continue
        rows.append({"Scrip Name": name, "Quantity": qty,
                     "Buy Price": buy, "Market Price": mkt})

    if not rows:
        raise ValueError("No holding rows found below the header.")
    return pd.DataFrame(rows)


def _suggest_tickers(scrips: list[str]) -> dict[str, str]:
    """Best-effort ticker for each scrip: remembered mappings first, then a
    normalised match against tickers already used in folios/clients."""
    out: dict[str, str] = {}
    try:
        remembered = db.get_ticker_map()
    except Exception:
        remembered = {}

    known: dict[str, str] = {}
    try:
        for s in db.get_all_smallcases():
            h = db.get_holdings(s["id"], active_only=False)
            for _, r in h.iterrows():
                k = db.scrip_key(r["scrip_name"])
                if k:
                    known.setdefault(k, str(r["ticker"]).upper())
    except Exception:
        pass

    for name in scrips:
        k = db.scrip_key(name)
        tk = remembered.get(k) or known.get(k, "")
        # Prefix match rescues truncated names ("SATIN CREDITCARE NET." vs
        # "SATIN CREDITCARE NETWORK LIMIT"), but only when the shorter key is
        # long enough to be distinctive — otherwise "GEE" would match anything.
        if not tk and len(k) >= 8:
            for kk, vv in list(remembered.items()) + list(known.items()):
                if len(kk) >= 8 and (kk.startswith(k) or k.startswith(kk)):
                    tk = vv
                    break
        out[name] = tk or ""
    return out


def _client_upload_holdings(cid: int, client: dict):
    """Upload a broker Consolidated Holding sheet and replace this client's book."""
    with st.container(border=True):
        st.markdown(
            f"Upload the **Consolidated Holding** export for **{client['name']}**. "
            "Quantities and buy prices are read from the sheet; current prices "
            "are fetched live, so the Market Price column is ignored."
        )
        st.warning("⚠️ Importing **replaces every holding** currently recorded "
                   "for this client.")

        up = st.file_uploader("Consolidated Holding (.xlsx / .xls)",
                              type=["xlsx", "xls"], key=f"cl_up_{cid}")
        if not up:
            return

        try:
            parsed = parse_consolidated_holding(up.read())
        except Exception as e:
            st.error(f"Could not read the file: {e}")
            return

        sugg = _suggest_tickers(parsed["Scrip Name"].tolist())
        parsed = parsed.copy()
        parsed.insert(0, "Include", True)
        parsed.insert(2, "Ticker", [sugg.get(n, "") for n in parsed["Scrip Name"]])
        parsed["Buy Value"] = (parsed["Quantity"] * parsed["Buy Price"]).round(2)

        auto = sum(1 for v in parsed["Ticker"] if v)
        st.success(f"Read **{len(parsed)}** holdings · "
                   f"**{auto}** ticker(s) filled in automatically.")
        st.info(
            "**Exchanges:** a plain symbol is resolved automatically — NSE, "
            "then NSE-SME (`-SM`), then BSE. For a BSE-only scrip you can be "
            "explicit with **`.BO`** (`TRUECOLORS.BO`, `CFF.BO`, or the scrip "
            "code `504092.BO`). Use **🔍 Verify Tickers** below to see exactly "
            "which listing and company each symbol resolves to."
        )

        edited = st.data_editor(
            parsed, hide_index=True, width="stretch", num_rows="fixed",
            key=f"cl_upedit_{cid}",
            column_config={
                "Include": st.column_config.CheckboxColumn("Include", width="small"),
                "Scrip Name": st.column_config.TextColumn(disabled=True, width="large"),
                "Ticker": st.column_config.TextColumn(
                    "Ticker", width="small",
                    help="NSE: plain symbol (SHILPAMED). BSE/SME: add .BO "
                         "(TRUECOLORS.BO) or use the scrip code (504092.BO)."),
                "Quantity": st.column_config.NumberColumn(format="%.0f", width="small"),
                "Buy Price": st.column_config.NumberColumn(format="₹%.2f"),
                "Market Price": st.column_config.NumberColumn(
                    disabled=True, format="₹%.2f",
                    help="From the sheet — informational only; live prices are used"),
                "Buy Value": st.column_config.NumberColumn(disabled=True, format="₹%.2f"),
            },
        )

        take = edited[edited["Include"] & (edited["Quantity"] > 0)].copy()
        take["Ticker"] = take["Ticker"].astype(str).str.strip().str.upper()
        missing = take[take["Ticker"] == ""]
        invested = float((take["Quantity"] * take["Buy Price"]).sum()) if not take.empty else 0.0

        if not missing.empty:
            st.warning(f"⚠️ {len(missing)} stock(s) still need a ticker: "
                       + ", ".join(missing["Scrip Name"].head(6).tolist()))

        # ── Verify ──────────────────────────────────────────────────────────
        vkey = f"cl_verify_{cid}"
        if st.button("🔍 Verify Tickers", key=f"cl_vbtn_{cid}",
                     disabled=take.empty,
                     help="Look each symbol up and show the company and price it "
                          "resolves to — catches wrong-exchange matches"):
            rows = []
            bar = st.progress(0.0, text="Verifying…")
            todo = take[take["Ticker"] != ""]
            for i, (_, r) in enumerate(todo.iterrows(), start=1):
                info = fin.resolve_ticker(r["Ticker"])
                sheet_px = float(r["Market Price"] or 0)
                drift = (abs(info["price"] - sheet_px) / sheet_px * 100
                         if info["ok"] and sheet_px > 0 else None)
                rows.append({
                    "Scrip Name": r["Scrip Name"],
                    "Ticker": r["Ticker"],
                    "Resolved Symbol": info["symbol"] if info["ok"] else "—",
                    "Resolved As": info["name"] or ("—" if info["ok"] else "NOT FOUND"),
                    "Exchange": info["exchange"] or "—",
                    "Live Price": info["price"],
                    "Sheet Price": sheet_px,
                    "Diff %": round(drift, 1) if drift is not None else None,
                })
            bar.empty()
            st.session_state[vkey] = rows

        vrows = st.session_state.get(vkey)
        if vrows:
            vdf = pd.DataFrame(vrows)
            bad = vdf[vdf["Resolved As"] == "NOT FOUND"]
            odd = vdf[(vdf["Diff %"].notna()) & (vdf["Diff %"] > 25)]
            st.markdown("**Verification**")
            st.dataframe(
                vdf.style.format({"Live Price": "₹{:,.2f}", "Sheet Price": "₹{:,.2f}",
                                  "Diff %": "{:.1f}%"}, na_rep="—"),
                width="stretch", hide_index=True,
            )
            if not bad.empty:
                st.error("❌ Not found on NSE or BSE: "
                         + ", ".join(bad["Ticker"].tolist())
                         + " — try the `.BO` suffix or the BSE scrip code.")
            if not odd.empty:
                st.warning(
                    "⚠️ Live price differs from the sheet by more than 25% for: "
                    + ", ".join(odd["Ticker"].tolist())
                    + ". Usually a wrong-exchange match (a different company with "
                      "the same code) — or simply a stale sheet. Worth a check.")
            if bad.empty and odd.empty:
                st.success("✅ All tickers resolved and prices look consistent.")

        mandate = float(client.get("mandate_amount") or 0)
        i1, i2 = st.columns([3, 1])
        with i1:
            msg = f"**{len(take)}** holdings · invested **₹{invested:,.2f}**"
            if mandate > 0:
                msg += f" · {invested / mandate * 100:.1f}% of mandate"
            st.markdown(msg)
        with i2:
            ok = missing.empty and not take.empty
            if st.button("✅ Import & Replace", key=f"cl_doup_{cid}",
                         type="primary", disabled=not ok, use_container_width=True):
                rows = [{"ticker": r["Ticker"], "scrip_name": r["Scrip Name"],
                         "units": float(r["Quantity"]), "buy_price": float(r["Buy Price"]),
                         "buy_date": date.today().strftime("%Y-%m-%d")}
                        for _, r in take.iterrows()]
                try:
                    db.replace_client_holdings(cid, rows)
                    db.save_ticker_mappings(
                        {r["Scrip Name"]: r["Ticker"] for _, r in take.iterrows()})
                except Exception as e:
                    st.error(f"Import failed — nothing was changed: {e}")
                    return
                st.session_state.pop(vkey, None)
                st.cache_data.clear()
                st.success(f"Imported {len(rows)} holdings for {client['name']}.")
                st.rerun()


def _client_copy_folio(cid: int, t: dict):
    """Replicate a folio's stocks for this client, scaled to a chosen amount."""
    with st.container(border=True):
        st.markdown("Replicate an existing folio's stocks for this client. "
                    "Quantities are scaled to the amount you deploy, using each "
                    "stock's weight in that folio and its current market price.")
        if not all_sc:
            st.info("No folios available to copy from.")
            return

        c1, c2 = st.columns([2, 1])
        with c1:
            fname = st.selectbox("Source folio", [s["name"] for s in all_sc],
                                 key=f"cl_srcf_{cid}")
        with c2:
            default_amt = t["idle_cash"] if t["idle_cash"] > 0 else t["mandate"]
            deploy = st.number_input("Amount to deploy (₹)", min_value=0.0, step=10000.0,
                                     value=float(max(default_amt, 0.0)),
                                     key=f"cl_amt_{cid}")

        src = next(s for s in all_sc if s["name"] == fname)
        sh = db.get_holdings(src["id"])
        if sh.empty:
            st.info("That folio has no holdings.")
            return

        src_tbl = build_holdings_table(sh, float(src["total_investable_amount"] or 0))
        if src_tbl.empty:
            st.info("Could not price that folio.")
            return

        wt_total = float(src_tbl["Weightage %"].sum()) or 100.0
        prev = []
        for _, r in src_tbl.iterrows():
            if str(r["Ticker"]).upper() == db.RESIDUAL_TICKER:
                continue
            share = float(r["Weightage %"]) / wt_total
            alloc = deploy * share
            price = float(r["Current Price"]) or float(r["Buy Price"])
            qty = int(alloc // price) if price > 0 else 0
            prev.append({"Include": qty > 0, "Scrip Name": r["Scrip Name"],
                         "Ticker": r["Ticker"], "Weight %": round(share * 100, 2),
                         "Price": price, "Qty": qty, "Amount": round(qty * price, 2)})

        if not prev:
            st.info("Nothing to copy.")
            return

        pdf = pd.DataFrame(prev)
        edited = st.data_editor(
            pdf, hide_index=True, width="stretch", key=f"cl_prev_{cid}",
            column_config={
                "Include": st.column_config.CheckboxColumn("Include", width="small"),
                "Scrip Name": st.column_config.TextColumn(disabled=True, width="large"),
                "Ticker": st.column_config.TextColumn(disabled=True, width="small"),
                "Weight %": st.column_config.NumberColumn(disabled=True, format="%.2f%%"),
                "Price": st.column_config.NumberColumn(disabled=True, format="₹%.2f"),
                "Qty": st.column_config.NumberColumn("Qty", format="%d",
                                                     help="Editable — adjust as needed"),
                "Amount": st.column_config.NumberColumn(disabled=True, format="₹%.2f"),
            },
        )
        take = edited[edited["Include"] & (edited["Qty"] > 0)]
        total = float((take["Qty"] * take["Price"]).sum()) if not take.empty else 0.0
        st.caption(f"{len(take)} stock(s) · deploying **₹{total:,.2f}** "
                   f"of ₹{deploy:,.2f} · residual ₹{deploy - total:,.2f}")

        if st.button("✅ Add these to client", key=f"cl_docopy_{cid}",
                     type="primary", disabled=take.empty):
            for _, r in take.iterrows():
                db.add_client_holding(cid, str(r["Ticker"]).upper(), r["Scrip Name"],
                                      float(r["Qty"]), float(r["Price"]),
                                      date.today().strftime("%Y-%m-%d"))
            st.success(f"Added {len(take)} holdings from {fname}.")
            st.rerun()


def _client_realized_panel(client: dict, cid: int, t: dict):
    """Realized-gains ledger: book sales, record past exits, review by FY."""
    with st.container(border=True):
        rt = t.get("realized_table", pd.DataFrame())
        rs = t.get("realized", _realized_summary(rt))

        r1, r2, r3, r4 = st.columns(4)
        with r1:
            metric_card("Total Realized", format_inr(rs["total"]),
                        "profit" if rs["total"] >= 0 else "loss")
        with r2:
            metric_card("Short Term (STCG)", format_inr(rs["stcg"]),
                        "profit" if rs["stcg"] >= 0 else "loss")
        with r3:
            metric_card("Long Term (LTCG)", format_inr(rs["ltcg"]),
                        "profit" if rs["ltcg"] >= 0 else "loss")
        with r4:
            metric_card("Transactions", str(rs["count"]))

        tab_book, tab_manual = st.tabs(["📕 Book a Sale", "✍️ Record Past Exit"])

        # ── Book a sale against a live holding ──────────────────────────────
        with tab_book:
            holdings = t["table"]
            if holdings.empty:
                st.info("No holdings to sell. Use **Record Past Exit** for "
                        "trades already closed.")
            else:
                st.caption("Sells from an existing holding — the position is "
                           "reduced (or removed) and the gain booked, in one step.")
                opts = {f"{r['Scrip Name']} ({r['Ticker']}) · {r['Units']:,.0f} units":
                        int(r["ID"]) for _, r in holdings.iterrows()}
                pick = st.selectbox("Holding", list(opts.keys()), key=f"rz_h_{cid}")
                hid = opts[pick]
                hrow = holdings[holdings["ID"] == hid].iloc[0]

                s1, s2, s3 = st.columns(3)
                with s1:
                    qty = st.number_input("Units to sell", min_value=0.0,
                                          max_value=float(hrow["Units"]),
                                          value=float(hrow["Units"]), step=1.0,
                                          key=f"rz_q_{cid}")
                with s2:
                    sp = st.number_input("Sell Price (₹)", min_value=0.0, step=0.5,
                                         value=float(hrow["Current Price"]),
                                         key=f"rz_sp_{cid}")
                with s3:
                    sd = st.date_input("Sell Date", value=date.today(), key=f"rz_sd_{cid}")

                chg = st.number_input("Charges / brokerage (₹) — optional",
                                      min_value=0.0, step=10.0, value=0.0,
                                      key=f"rz_ch_{cid}")

                gross = qty * sp
                cost = qty * float(hrow["Buy Price"])
                net = gross - cost - chg
                st.markdown(
                    f"Sell value **₹{gross:,.2f}** − cost **₹{cost:,.2f}**"
                    + (f" − charges ₹{chg:,.2f}" if chg else "")
                    + f" = **{format_inr(net)}**"
                )

                if st.button("📕 Book Sale", key=f"rz_book_{cid}", type="primary",
                             disabled=qty <= 0 or sp <= 0):
                    try:
                        db.book_client_sale(cid, hid, qty, sp,
                                            sd.strftime("%Y-%m-%d"), chg)
                    except Exception as e:
                        st.error(f"Could not book the sale: {e}")
                    else:
                        st.cache_data.clear()
                        st.success(f"Booked — realized {format_inr(net)}.")
                        st.rerun()

        # ── Manually record an already-closed trade ─────────────────────────
        with tab_manual:
            st.caption("For exits made before this client was set up here.")
            with st.form(f"rz_form_{cid}"):
                m1, m2, m3 = st.columns(3)
                with m1:
                    nm = st.text_input("Scrip Name *")
                    tkr = st.text_input("Ticker")
                with m2:
                    munits = st.number_input("Units", min_value=0.0, step=1.0)
                    mbp = st.number_input("Buy Price (₹)", min_value=0.0, step=0.5)
                with m3:
                    msp = st.number_input("Sell Price (₹)", min_value=0.0, step=0.5)
                    mchg = st.number_input("Charges (₹)", min_value=0.0, step=10.0)
                d1, d2 = st.columns(2)
                with d1:
                    mbd = st.date_input("Buy Date", value=date.today() - timedelta(days=365))
                with d2:
                    msd = st.date_input("Sell Date", value=date.today())
                mnote = st.text_input("Notes")

                if st.form_submit_button("➕ Add to Ledger", type="primary"):
                    if not nm.strip() or munits <= 0 or msp <= 0:
                        st.error("Scrip name, units and sell price are required.")
                    else:
                        db.add_client_realized(
                            cid, nm.strip(), munits, mbp, msp,
                            mbd.strftime("%Y-%m-%d"), msd.strftime("%Y-%m-%d"),
                            tkr.strip().upper(), mchg, mnote.strip())
                        st.cache_data.clear()
                        st.success("Added to the realized ledger.")
                        st.rerun()

        # ── Ledger ──────────────────────────────────────────────────────────
        st.markdown("---")
        if rt.empty:
            st.info("No realized transactions yet.")
            return

        fys = ["All"] + sorted(rt["FY"].unique().tolist(), reverse=True)
        f1, f2 = st.columns([1, 3])
        with f1:
            fy = st.selectbox("Financial Year", fys, key=f"rz_fy_{cid}")
        view = rt if fy == "All" else rt[rt["FY"] == fy]

        if fy != "All":
            vs = _realized_summary(view)
            st.caption(f"**{fy}** — realized {format_inr(vs['total'])} "
                       f"(STCG {format_inr(vs['stcg'])}, LTCG {format_inr(vs['ltcg'])}) "
                       f"across {vs['count']} transaction(s)")

        show = view.drop(columns=["ID"])
        st.dataframe(
            show.style
                .map(color_pnl, subset=["Realized P/L", "Return %"])
                .format({"Units": "{:,.2f}", "Buy Price": "₹{:,.2f}",
                         "Sell Price": "₹{:,.2f}", "Buy Value": "₹{:,.0f}",
                         "Sell Value": "₹{:,.0f}", "Charges": "₹{:,.0f}",
                         "Realized P/L": "₹{:,.0f}", "Return %": "{:+.2f}%"}),
            width="stretch", hide_index=True,
            height=min(460, 50 + 35 * len(show)),
        )

        stamp = datetime.now().strftime("%Y%m%d")
        safe = "".join(ch if ch.isalnum() else "_" for ch in client["name"])
        st.download_button(
            "⬇️ Download Realized Gains (CSV)",
            data=show.to_csv(index=False).encode("utf-8"),
            file_name=f"{safe}_realized_{stamp}.csv", mime="text/csv",
            key=f"rz_dl_{cid}")

        with st.expander("🗑️ Remove an entry"):
            dopts = {f"{r['Scrip Name']} · {r['Sell Date']} · "
                     f"{format_inr(r['Realized P/L'])}": int(r["ID"])
                     for _, r in view.iterrows()}
            if dopts:
                dsel = st.selectbox("Entry", list(dopts.keys()), key=f"rz_del_{cid}")
                st.caption("Removing a booked sale does **not** restore the "
                           "holding — re-add it manually if needed.")
                if st.button("🗑️ Delete entry", key=f"rz_delbtn_{cid}"):
                    db.delete_client_realized(dopts[dsel])
                    st.cache_data.clear()
                    st.success("Entry removed.")
                    st.rerun()


def _client_settings(client: dict, cid: int):
    with st.container(border=True):
        with st.form(f"cl_set_{cid}"):
            s1, s2, s3 = st.columns([3, 1, 2])
            with s1:
                nm = st.text_input("Client Name", value=client["name"])
            with s2:
                cd = st.text_input("Code", value=client.get("code") or "")
            with s3:
                md = st.number_input("Mandated Amount (₹)", min_value=0.0, step=50000.0,
                                     value=float(client.get("mandate_amount") or 0))
            nt = st.text_input("Notes", value=client.get("notes") or "")
            if st.form_submit_button("💾 Save Changes", type="primary"):
                db.update_client(cid, name=nm.strip(), code=cd.strip(),
                                 mandate_amount=md, notes=nt.strip())
                st.success("Client updated.")
                st.rerun()

        ck = f"cl_confirm_del_{cid}"
        if st.session_state.get(ck):
            st.warning(f"Delete **{client['name']}** and all their holdings?")
            y, n = st.columns(2)
            if y.button("✅ Yes, delete", key=f"cl_dy_{cid}", type="primary"):
                db.delete_client(cid)
                st.session_state.pop(ck, None)
                st.session_state.pop("client_view", None)
                st.success("Client deleted.")
                st.rerun()
            if n.button("✖ Cancel", key=f"cl_dn_{cid}"):
                st.session_state.pop(ck, None)
                st.rerun()
        else:
            if st.button("🗑️ Delete Client", key=f"cl_delc_{cid}",
                         help="Removes the client and every holding recorded for them"):
                st.session_state[ck] = True
                st.rerun()


def _client_statement(client: dict, table: pd.DataFrame, t: dict):
    with st.container(border=True):
        st.markdown(f"### {client['name']} — Portfolio Statement")
        cap = f"As on {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
        if client.get("code"):
            cap = f"Client Code **{client['code']}** · " + cap
        st.caption(cap)

        q1, q2, q3, q4, q5 = st.columns(5)
        q1.metric("Mandate", format_inr(t["mandate"]))
        q2.metric("Invested", format_inr(t["invested"]))
        q3.metric("Market Value", format_inr(t["market_value"]))
        q4.metric("Unrealised P/L", format_inr(t["pnl"]), f"{t['pnl_pct']:+.2f}%")
        q5.metric("Realized P/L", format_inr(t["realized_pl"]))
        if not t.get("realized_table", pd.DataFrame()).empty:
            st.caption("The workbook includes a **Realized Gains** sheet with the "
                       "full ledger and STCG / LTCG split.")

        stamp = datetime.now().strftime("%Y%m%d")
        safe = "".join(ch if ch.isalnum() else "_" for ch in client["name"])
        xls = build_client_excel(client, table, t)
        if xls:
            st.download_button("⬇️ Download Client Statement (Excel)", data=xls,
                               file_name=f"{safe}_statement_{stamp}.xlsx",
                               mime="application/vnd.openxmlformats-officedocument."
                                    "spreadsheetml.sheet",
                               key=f"cl_xls_{client['id']}")
        elif not table.empty:
            st.download_button("⬇️ Download Client Statement (CSV)",
                               data=table.drop(columns=["ID"]).to_csv(index=False).encode(),
                               file_name=f"{safe}_statement_{stamp}.csv",
                               mime="text/csv", key=f"cl_csv_{client['id']}")
        st.caption("Tip: Ctrl+P on this page prints a clean PDF.")


# ── Mutual Fund Dashboard ────────────────────────────────────────────────────

def render_mutual_funds():
    st.title("📊 Mutual Fund Portfolio")
    st.caption(f"Live NAV from MFAPI.in · Last refreshed: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")

    try:
        all_mf = db.get_all_mutual_funds()
    except Exception as _e:
        st.error(f"Database error: {_e}")
        return

    # ── Add Fund ────────────────────────────────────────────────────────────
    with st.expander("➕ Add Mutual Fund", expanded=not all_mf):
        st.markdown("**Step 1 — Search for a fund**")
        mf_search_q = st.text_input(
            "Search fund name",
            placeholder="e.g. SBI Bluechip, HDFC Midcap, Parag Parikh...",
            key="mf_search_q",
        )
        search_results = []
        if mf_search_q and len(mf_search_q) >= 3:
            with st.spinner("Searching AMFI database..."):
                search_results = fin.search_mutual_funds(mf_search_q)

        selected_scheme_code = None
        selected_scheme_name = ""
        mf_meta = {}
        if search_results:
            fund_options = {r["schemeName"]: r["schemeCode"] for r in search_results[:40]}
            chosen_name = st.selectbox(
                "Select Fund", options=list(fund_options.keys()), key="mf_sel"
            )
            selected_scheme_code = fund_options[chosen_name]
            selected_scheme_name = chosen_name
            with st.spinner("Fetching fund details..."):
                mf_meta = fin.fetch_mf_nav(selected_scheme_code)
            ci1, ci2, ci3 = st.columns(3)
            ci1.info(f"**AMC:** {mf_meta.get('fund_house') or '—'}")
            ci2.info(f"**Category:** {mf_meta.get('scheme_category') or '—'}")
            ci3.info(f"**Current NAV:** ₹{mf_meta.get('nav', 0):,.4f}  ({mf_meta.get('nav_date', '')})")

        st.markdown("**Step 2 — Enter your investment details**")
        with st.form("add_mf_form"):
            fc1, fc2 = st.columns(2)
            with fc1:
                # Invested amount instead of units — units calculated internally
                mf_invested = st.number_input(
                    "Amount Invested (₹)", min_value=0.0, step=1000.0,
                    format="%.2f", key="mf_invested",
                    help="Total ₹ amount you put into this fund",
                )
                mf_avg_nav = st.number_input(
                    "Average Purchase NAV (₹)", min_value=0.0, step=0.01,
                    key="mf_avg_nav",
                    help="Average NAV at which you purchased (check your statement)",
                )
            with fc2:
                mf_date  = st.date_input("Purchase / Start Date", value=date.today(), key="mf_date")
                mf_folio = st.text_input("Folio Number (optional)", key="mf_folio")
            mf_notes  = st.text_input("Notes (optional)", key="mf_notes")
            mf_submit = st.form_submit_button("➕ Add Fund")
            if mf_submit:
                if not selected_scheme_code:
                    st.error("Please search and select a fund first (Step 1).")
                elif mf_invested <= 0 or mf_avg_nav <= 0:
                    st.error("Amount Invested and Average NAV must be greater than 0.")
                else:
                    # Calculate units from invested amount / avg NAV
                    computed_units = round(mf_invested / mf_avg_nav, 4)
                    meta = fin.fetch_mf_nav(selected_scheme_code)
                    db.add_mutual_fund(
                        scheme_code=selected_scheme_code,
                        fund_name=selected_scheme_name,
                        amc=meta.get("fund_house", ""),
                        category=meta.get("scheme_category", ""),
                        units=computed_units,
                        avg_nav=mf_avg_nav,
                        purchase_date=str(mf_date),
                        folio_number=mf_folio,
                        notes=mf_notes,
                    )
                    st.success(f"✅ Added: {selected_scheme_name}  ({computed_units} units @ ₹{mf_avg_nav})")
                    st.rerun()

    if not all_mf:
        st.info("No mutual funds added yet. Use the form above to add your first fund.")
        return

    # ── Fetch live NAVs ─────────────────────────────────────────────────────
    scheme_codes = [mf["scheme_code"] for mf in all_mf if mf.get("scheme_code")]
    with st.spinner("Fetching live NAVs..."):
        nav_data = fin.fetch_mf_nav_batch(scheme_codes)

    # ── Build holdings table ─────────────────────────────────────────────────
    rows = []
    total_invested = 0.0
    total_current  = 0.0
    for mf in all_mf:
        sc       = mf.get("scheme_code")
        nav_info = nav_data.get(sc, {}) if sc else {}
        cur_nav  = float(nav_info.get("nav", 0) or 0)
        units    = float(mf.get("units", 0) or 0)
        avg_nav  = float(mf.get("avg_nav", 0) or 0)
        invested = round(units * avg_nav, 2)
        cur_val  = round(units * cur_nav, 2) if cur_nav > 0 else 0.0
        abs_ret  = round(cur_val - invested, 2)
        pct_ret  = round((abs_ret / invested * 100), 2) if invested > 0 else 0.0
        xirr_val = None
        if cur_nav > 0 and avg_nav > 0 and units > 0:
            xirr_val = fin.calculate_xirr(
                mf.get("purchase_date", ""), avg_nav, units, cur_nav
            )
        total_invested += invested
        total_current  += cur_val
        rows.append({
            "Fund Name":      mf["fund_name"],
            "AMC":            mf.get("amc") or nav_info.get("fund_house", ""),
            "Category":       mf.get("category") or nav_info.get("scheme_category", ""),
            "Avg NAV ₹":     round(avg_nav, 4),
            "Current NAV ₹": round(cur_nav, 4),
            "NAV Date":       nav_info.get("nav_date", ""),
            "Invested ₹":    invested,
            "Cur Value ₹":   cur_val,
            "P/L ₹":         abs_ret,
            "Return %":       pct_ret,
            "XIRR %":         f"{xirr_val:.2f}%" if xirr_val is not None else "—",
            "_id":             mf["id"],
            "_units":          units,
            "_avg_nav":        avg_nav,
            "_folio":          mf.get("folio_number", ""),
        })

    total_pnl = round(total_current - total_invested, 2)
    total_ret = round(total_pnl / total_invested * 100, 2) if total_invested > 0 else 0.0

    # ── Summary metrics ─────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    def _mf_metric(col, label, val, is_pct=False, color="white"):
        if is_pct:
            display = f"{val:+.2f}%"
        else:
            display = f"₹{val:,.0f}"
        col.markdown(
            f"""<div style="background:linear-gradient(135deg,#1e2a3a,#0d1b2a);
            border-radius:12px;padding:18px;text-align:center;border:1px solid #2d4a6a;">
            <p style="color:#8899aa;font-size:11px;letter-spacing:1px;margin:0">{label}</p>
            <p style="color:{color};font-size:22px;font-weight:700;margin:5px 0">{display}</p></div>""",
            unsafe_allow_html=True,
        )
    _mf_metric(m1, "TOTAL INVESTED", total_invested)
    _mf_metric(m2, "CURRENT VALUE", total_current)
    _mf_metric(m3, "TOTAL P/L", total_pnl, color="#4caf50" if total_pnl >= 0 else "#f44336")
    _mf_metric(m4, "OVERALL RETURN", total_ret, is_pct=True,
               color="#4caf50" if total_ret >= 0 else "#f44336")
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Holdings table (no Units column shown) ───────────────────────────────
    if rows:
        df = pd.DataFrame(rows)
        display_df = df.drop(columns=["_id", "_units", "_avg_nav", "_folio"])
        st.dataframe(
            display_df.style
                .map(color_pnl, subset=["P/L ₹", "Return %"])
                .format({
                    "Avg NAV ₹":     "₹{:,.4f}",
                    "Current NAV ₹": "₹{:,.4f}",
                    "Invested ₹":    "₹{:,.2f}",
                    "Cur Value ₹":   "₹{:,.2f}",
                    "P/L ₹":         "₹{:,.2f}",
                    "Return %":       "{:.2f}%",
                }),
            width="stretch", hide_index=True,
        )

    # ── Edit / Delete per fund ───────────────────────────────────────────────
    st.subheader("Manage Holdings")
    for row in rows:
        mf_id = row["_id"]
        with st.expander(f"⚙️ {row['Fund Name']}", expanded=False):
            ec1, ec2, ec3, ec4 = st.columns([2, 2, 2, 1])
            # Edit by invested amount — keep units hidden
            cur_invested = round(row["_units"] * row["_avg_nav"], 2)
            new_invested = ec1.number_input(
                "Amount Invested (₹)", value=cur_invested,
                min_value=0.0, step=1000.0, format="%.2f",
                key=f"mfe_inv_{mf_id}",
            )
            new_avg_nav = ec2.number_input(
                "Avg NAV ₹", value=row["_avg_nav"],
                min_value=0.0, step=0.01,
                key=f"mfe_nav_{mf_id}",
            )
            new_folio = ec3.text_input(
                "Folio No.", value=row["_folio"],
                key=f"mfe_folio_{mf_id}",
            )
            ec4.markdown("<br>", unsafe_allow_html=True)
            col_save, col_del = ec4.columns(2)
            if col_save.button("💾", key=f"mfe_save_{mf_id}", help="Save changes"):
                new_units = round(new_invested / new_avg_nav, 4) if new_avg_nav > 0 else 0
                db.update_mutual_fund(mf_id, units=new_units, avg_nav=new_avg_nav,
                                      folio_number=new_folio)
                st.success("Updated!")
                st.rerun()
            if col_del.button("🗑️", key=f"mfe_del_{mf_id}", help="Delete this fund"):
                db.delete_mutual_fund(mf_id)
                st.rerun()

    # ── Excel / CSV download ─────────────────────────────────────────────────
    st.markdown("---")
    try:
        import openpyxl  # noqa
        dl_buf = io.BytesIO()
        with pd.ExcelWriter(dl_buf, engine="openpyxl") as writer:
            pd.DataFrame(rows).drop(columns=["_id", "_units", "_avg_nav", "_folio"]).to_excel(
                writer, index=False, sheet_name="MF Holdings"
            )
        dl_buf.seek(0)
        st.download_button("⬇️ Download Excel", data=dl_buf,
                           file_name="mutual_fund_holdings.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception:
        csv_bytes = (pd.DataFrame(rows)
                     .drop(columns=["_id", "_units", "_avg_nav", "_folio"])
                     .to_csv(index=False).encode())
        st.download_button("⬇️ Download CSV", data=csv_bytes,
                           file_name="mutual_fund_holdings.csv", mime="text/csv")


# ── Router ──────────────────────────────────────────────────────────────────

if nav == "🏠 Master Dashboard":
    render_master_dashboard()
elif nav == "📊 Mutual Funds":
    render_mutual_funds()
elif nav == "📰 News":
    render_news_page()
elif nav == "👥 Clients":
    render_clients()
elif nav == "✅ Work Tracker":
    render_work_tracker()
elif nav == "📣 Weekly Update":
    render_weekly_update()
else:
    # Find the matching smallcase
    for sc in all_sc:
        label = f"{'🧪' if sc['is_design_mode'] else '📁'} {sc['name']}"
        if nav == label:
            render_smallcase(sc)
            break
