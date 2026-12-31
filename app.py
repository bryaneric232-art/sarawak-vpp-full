from datetime import datetime
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Sarawak VPP AI Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {background: #0B2419; color: #F3EBD3;}
        [data-testid="stHeader"] {background: transparent;}
        [data-testid="stSidebar"] {background: #071A11; border-right: 1px solid #8C7326;}
        .block-container {padding-top: 2.5rem; padding-bottom: 2.5rem;}
        h1, h2, h3 {color: #E8C15A !important;}
        [data-testid="stMetric"] {
            background: #10301F;
            border: 1px solid #8C7326;
            border-top: 3px solid #D4AF37;
            border-radius: 10px;
            padding: 0.8rem 0.9rem;
        }
        [data-testid="stMetricValue"] {font-size: 1.45rem; font-weight: 700; color: #F2CF6B;}
        .stButton button, .stDownloadButton button {
            background: #10301F; color: #F2CF6B; border: 1px solid #D4AF37;
        }
        .stButton button:hover, .stDownloadButton button:hover {
            background: #1A4630; color: #FFE49A; border-color: #F2CF6B;
        }
        .stButton button[kind="primary"] {background: #D4AF37; color: #071A11; font-weight: 700;}
        .stButton button[kind="primary"]:hover {background: #F2CF6B; color: #071A11;}
        .hero-card {
            background: linear-gradient(120deg, #123D28, #071A11);
            border: 1px solid #D4AF37;
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 1rem;
        }
        .status-badge, .mode-pill {
            display: inline-block;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
            margin-bottom: 0.6rem;
        }
        .status-badge {background: #D4AF37; color: #071A11;}
        .mode-pill {color: #F2CF6B; border: 1px solid #D4AF37; margin-left: 0.4rem;}

        /* Gold text */
        .stApp p, .stApp li, .stApp label, .stApp label p,
        [data-testid="stMetricLabel"] *, [data-testid="stWidgetLabel"] *,
        [data-testid="stAlert"] *, [data-testid="stSliderTickBar"] *,
        [data-testid="stCaptionContainer"] * {color: #F2CF6B !important;}

        /* Dark background for boxes and menus, so gold text is readable */
        [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"],
        [data-testid="stNumberInput"] button, [data-baseweb="popover"] ul {
            background-color: #10301F !important;
        }
        [data-baseweb="select"] *, [data-baseweb="input"] input,
        [data-testid="stNumberInput"] button, [data-baseweb="popover"] li {color: #F2CF6B !important;}

        /* Keep dark text on gold buttons and badge */
        .stButton button p, .stDownloadButton button p {color: inherit !important;}
        .stButton button[kind="primary"] p {color: #071A11 !important;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- PRESET SCENARIOS ---
SCENARIOS = {
    "Kustom / Manual": None,
    "☀️ Tengah Hari Cerah (Lebihan Solar)": {
        "lokasi": "Sibu (Komuniti & Komersial)",
        "cuaca": "Cerah Terik",
        "solar_max": 950,
        "bateri_kwh": 1500,
        "bateri_pct": 55,
        "beban_kw": 430,
        "jam_simulasi": 13,
    },
    "🌧️ Monsun Timur Laut (Hujan Lebat)": {
        "lokasi": "Luar Bandar (Grid Mikro Solar)",
        "cuaca": "Hujan Lebat",
        "solar_max": 600,
        "bateri_kwh": 1200,
        "bateri_pct": 68,
        "beban_kw": 380,
        "jam_simulasi": 15,
    },
    "🏭 Puncak Industri Sama Jaya": {
        "lokasi": "Kuching (Zon Perindustrian Sama Jaya)",
        "cuaca": "Separa Cerah",
        "solar_max": 1200,
        "bateri_kwh": 2500,
        "bateri_pct": 18,
        "beban_kw": 760,
        "jam_simulasi": 19,
    },
}

# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-card">
        <h2 style="margin:0;">⚡ Sarawak Virtual Power Plant (VPP) — Autonomous AI Agent</h2>
        <p style="margin:0.35rem 0 0 0; opacity:0.85;">
            Sistem Pengurusan Grid Mikro Pintar, Kawalan BESS &amp; Pengoptimuman Tenaga Hijau · Selaras dengan PCDS 2030
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR CONTROLS ---
NILAI_ASAL = {
    "lokasi": "Sibu (Komuniti & Komersial)",
    "cuaca": "Cerah Terik",
    "jam_simulasi": 12,
    "solar_max": 650,
    "bateri_kwh": 1000,
    "bateri_pct": 60,
    "beban_kw": 420,
    "tarif": 0.35,
}
for kunci, nilai in NILAI_ASAL.items():
    st.session_state.setdefault(kunci, nilai)


def terapkan_senario():
    s = SCENARIOS[st.session_state["senario"]]
    if s:
        st.session_state.update(s)


with st.sidebar:
    st.header("🎛️ Senario Pantas")
    st.selectbox("Pilih Profil Simulasi", list(SCENARIOS.keys()), key="senario")
    st.button("⚡ Terapkan Senario", use_container_width=True, on_click=terapkan_senario)

    st.divider()
    st.header("⚙️ Parameter Lokasi & Grid")

    lokasi_options = [
        "Sibu (Komuniti & Komersial)",
        "Kuching (Zon Perindustrian Sama Jaya)",
        "Bintulu (Hab Tenaga)",
        "Luar Bandar (Grid Mikro Solar)",
    ]
    cuaca_options = ["Hujan Lebat", "Mendung", "Separa Cerah", "Cerah Terik"]

    lokasi = st.selectbox("Zon Grid Sarawak", lokasi_options, key="lokasi")
    cuaca = st.select_slider("Ramalan Cuaca Semasa", options=cuaca_options, key="cuaca")
    jam_simulasi = st.slider("Jam Operasi Semasa (24 Jam)", 0, 23, key="jam_simulasi")
    kapasiti_solar_maks = st.slider("Kapasiti Maksimum Solar (kW)", 200, 1500, step=50, key="solar_max")
    kapasiti_bateri_kwh = st.number_input(
        "Kapasiti Maksimum Bateri (kWh)", min_value=100, max_value=10000, step=100, key="bateri_kwh"
    )
    paras_bateri_pct = st.slider("Paras Caj Bateri Semasa (%)", 5, 100, key="bateri_pct")
    beban_semasa_kw = st.slider("Permintaan Beban Semasa (kW)", 100, 800, key="beban_kw")
    tarif_rm_per_kwh = st.number_input(
        "Tarif Elektrik (RM/kWh)", min_value=0.05, max_value=2.0, step=0.01, key="tarif"
    )

# --- ENERGY SIMULATION ENGINE ---
faktor_cuaca = {
    "Hujan Lebat": 0.15,
    "Mendung": 0.45,
    "Separa Cerah": 0.75,
    "Cerah Terik": 1.0,
}

kecekapan_cuaca = faktor_cuaca[cuaca]
# Modulate solar slightly by hour of day so changing jam_simulasi feels
