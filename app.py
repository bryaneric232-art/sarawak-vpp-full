from datetime import datetime
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Sarawak VPP · Autonomous AI Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- THEME ENGINE (OLD MONEY × MODERN COLOURFUL) ---
THEMES = {
    "👑 Mixed: Emerald Gold & Neon": {
        "bg": "radial-gradient(circle at 12% 10%, #0D2920 0%, #06130E 55%, #040A08 100%)",
        "sidebar_bg": "#05100C",
        "card_bg": "linear-gradient(145deg, rgba(16, 42, 33, 0.88), rgba(7, 20, 15, 0.94))",
        "border": "rgba(212, 175, 55, 0.45)",
        "accent_gold": "#D4AF37",
        "accent_primary": "#00F0FF",
        "accent_secondary": "#FF2E97",
        "accent_solar": "#FFB020",
        "accent_green": "#10E89A",
        "text": "#F8F5EE",
        "muted": "rgba(248, 245, 238, 0.72)",
        "font_header": "'Playfair Display', Georgia, serif",
    },
    "🏛️ Pure Old Money: Sovereign Ivory": {
        "bg": "linear-gradient(160deg, #F6F1E7 0%, #EDE5D5 100%)",
        "sidebar_bg": "#E7DEC9",
        "card_bg": "linear-gradient(145deg, rgba(255, 252, 245, 0.95), rgba(242, 234, 218, 0.95))",
        "border": "rgba(139, 108, 42, 0.42)",
        "accent_gold": "#8B6C2A",
        "accent_primary": "#1B4332",
        "accent_secondary": "#7F1D1D",
        "accent_solar": "#B45309",
        "accent_green": "#2D6A4F",
        "text": "#1C2520",
        "muted": "rgba(28, 37, 32, 0.72)",
        "font_header": "'Playfair Display', Georgia, serif",
    },
    "🌈 Pure Modern: Cyberpunk Grid": {
        "bg": "radial-gradient(circle at 80% 10%, #1F1147 0%, #090A1A 55%, #05060F 100%)",
        "sidebar_bg": "#080917",
        "card_bg": "linear-gradient(145deg, rgba(26, 22, 62, 0.85), rgba(11, 13, 33, 0.92))",
        "border": "rgba(0, 240, 255, 0.45)",
        "accent_gold": "#FDE047",
        "accent_primary": "#00F0FF",
        "accent_secondary": "#FF00AA",
        "accent_solar": "#FF9E00",
        "accent_green": "#00FF9C",
        "text": "#F1F5F9",
        "muted": "rgba(241, 245, 249, 0.72)",
        "font_header": "'Space Grotesk', sans-serif",
    },
}

# --- PRESET SCENARIOS ---
SCENARIOS = {
    "Kustom / Manual": None,
    "☀️ Tengah Hari Cerah (Lebihan Solar)": {
        "lokasi": "Sibu (Komuniti & Kom
