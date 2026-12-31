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
        .block-container {padding-top: 1.35rem; padding-bottom: 2.5rem;}
        [data-testid="stSidebar"] {
            background-image: linear-gradient(180deg, rgba(124,58,237,0.16), rgba(236,72,153,0.10), rgba(6,182,212,0.14));
        }
        .hero-card {
            background: linear-gradient(120deg, #4F46E5, #9333EA, #DB2777);
            color: #FFFFFF;
            border-radius: 18px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1rem;
            box-shadow: 0 10px 28px rgba(147,51,234,0.30);
        }
        .hero-card h2, .hero-card p {color: #FFFFFF;}

        /* Colourful metric cards */
        [data-testid="stMetric"] {
            border-radius: 16px;
            padding: 0.9rem 1rem;
            height: 100%;
        }
        [data-testid="stMetric"] [data-testid="stMetricLabel"],
        [data-testid="stMetric"] [data-testid="stMetricLabel"] p,
        [data-testid="stMetric"] [data-testid="stMetricValue"] {color: #FFFFFF;}
        [data-testid="stMetricValue"] {font-size: 1.55rem; font-weight: 700;}
        [data-testid="stMetricDelta"] {
            background: rgba(255,255,255,0.92);
            border-radius: 999px;
            padding: 0.1rem 0.55rem;
            width: fit-content;
        }
        [data-testid="stHorizontalBlock"] > div:nth-child(1) [data-testid="stMetric"] {background: linear-gradient(135deg, #B45309, #C2410C);}
        [data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stMetric"] {background: linear-gradient(135deg, #2563EB, #4F46E5);}
        [data-testid="stHorizontalBlock"] > div:nth-child(3) [data-testid="stMetric"] {background: linear-gradient(135deg, #047857, #0F766E);}
        [data-testid="stHorizontalBlock"] > div:nth-child(4) [data-testid="stMetric"] {background: linear-gradient(135deg, #BE185D, #E11D48);}
        [data-testid="stHorizontalBlock"] > div:nth-child(5) [data-testid="stMetric"] {background: linear-gradient(135deg, #7C3AED, #9333EA);}

        .stProgress [role="progressbar"] > div > div {
            background-image: linear-gradient(90deg, #06B6D4, #8B5CF6, #EC4899);
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 12px;
            border: 1.5px solid #8B5CF6;
            font-weight: 600;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #4F46E5, #9333EA, #DB2777);
            color: #FFFFFF;
            border: none;
        }
        h3 {border-left: 6px solid #A855F7; padding-left: 0.7rem !important;}
        .status-badge, .mode-pill {
            display: inline-block;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
            color: #FFFFFF;
            margin-bottom: 0.6rem;
        }
        .status-badge {background: linear-gradient(90deg, #047857, #0E7490);}
        .mode-pill {background: linear-gradient(90deg, #C2410C, #BE185D); margin-left: 0.4rem;}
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
with st.sidebar:
    st.header("🎛️ Senario Pantas")
    pilihan_senario = st.selectbox("Pilih Profil Simulasi", list(SCENARIOS.keys()))

    if st.button("⚡ Terapkan Senario", use_container_width=True) and SCENARIOS[pilihan_senario]:
        s = SCENARIOS[pilihan_senario]
        st.session_state["lokasi"] = s["lokasi"]
        st.session_state["cuaca"] = s["cuaca"]
        st.session_state["solar_max"] = s["solar_max"]
        st.session_state["bateri_kwh"] = s["bateri_kwh"]
        st.session_state["bateri_pct"] = s["bateri_pct"]
        st.session_state["beban_kw"] = s["beban_kw"]
        st.session_state["jam_simulasi"] = s["jam_simulasi"]
        st.rerun()

    st.divider()
    st.header("⚙️ Parameter Lokasi & Grid")

    lokasi_options = [
        "Sibu (Komuniti & Komersial)",
        "Kuching (Zon Perindustrian Sama Jaya)",
        "Bintulu (Hab Tenaga)",
        "Luar Bandar (Grid Mikro Solar)",
    ]
    cuaca_options = ["Hujan Lebat", "Mendung", "Separa Cerah", "Cerah Terik"]

    lokasi = st.selectbox(
        "Zon Grid Sarawak",
        lokasi_options,
        index=lokasi_options.index(st.session_state.get("lokasi", lokasi_options[0])),
        key="lokasi_select",
    )
    cuaca = st.select_slider(
        "Ramalan Cuaca Semasa",
        options=cuaca_options,
        value=st.session_state.get("cuaca", "Cerah Terik"),
    )
    jam_simulasi = st.slider(
        "Jam Operasi Semasa (24 Jam)",
        0,
        23,
        value=st.session_state.get("jam_simulasi", 12),
    )
    kapasiti_solar_maks = st.slider(
        "Kapasiti Maksimum Solar (kW)",
        200,
        1500,
        value=st.session_state.get("solar_max", 650),
        step=50,
    )
    kapasiti_bateri_kwh = st.number_input(
        "Kapasiti Maksimum Bateri (kWh)",
        min_value=100,
        max_value=10000,
        value=st.session_state.get("bateri_kwh", 1000),
        step=100,
    )
    paras_bateri_pct = st.slider(
        "Paras Caj Bateri Semasa (%)",
        5,
        100,
        value=st.session_state.get("bateri_pct", 60),
    )
    beban_semasa_kw = st.slider(
        "Permintaan Beban Semasa (kW)",
        100,
        800,
        value=st.session_state.get("beban_kw", 420),
    )

# --- ENERGY SIMULATION ENGINE ---
faktor_cuaca = {
    "Hujan Lebat": 0.15,
    "Mendung": 0.45,
    "Separa Cerah": 0.75,
    "Cerah Terik": 1.0,
}

kecekapan_cuaca = faktor_cuaca[cuaca]
# Modulate solar slightly by hour of day so changing jam_simulasi feels alive
faktor_jam = max(0.0, float(np.sin((jam_simulasi - 6) * np.pi / 12))) if 6 <= jam_simulasi <= 18 else 0.0
penjanaan_solar_kw = round(kapasiti_solar_maks * kecekapan_cuaca * faktor_jam, 1)
baki_tenaga_kw = round(penjanaan_solar_kw - beban_semasa_kw, 1)
tenaga_bateri_kwh = round((paras_bateri_pct / 100) * kapasiti_bateri_kwh, 1)

tarif_rm_per_kwh = 0.35
faktor_karbon_kg_per_kwh = 0.65
tenaga_hijau_digunakan_kw = min(penjanaan_solar_kw, beban_semasa_kw)
penjimatan_sejam_rm = round(tenaga_hijau_digunakan_kw * tarif_rm_per_kwh, 2)
karbon_dijimatkan_kg = round(tenaga_hijau_digunakan_kw * faktor_karbon_kg_per_kwh, 1)

nisbah_hijau_pct = min(100, int(round((tenaga_hijau_digunakan_kw / max(beban_semasa_kw, 1)) * 100)))
skor_kestabilan = max(
    15,
    min(
        100,
        int(
            55
            + (nisbah_hijau_pct * 0.25)
            + (paras_bateri_pct * 0.2)
            - (15 if paras_bateri_pct < 20 and baki_tenaga_kw < 0 else 0)
        ),
    ),
)

# --- METRICS ROW ---
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric(
    "☀️ Penjanaan Solar",
    f"{penjanaan_solar_kw} kW",
    f"{int(kecekapan_cuaca * faktor_jam * 100)}% output semasa",
)
col2.metric(
    "🏭 Permintaan Beban",
    f"{beban_semasa_kw} kW",
    f"{baki_tenaga_kw:+.1f} kW imbangan",
    delta_color="normal" if baki_tenaga_kw >= 0 else "inverse",
)
col3.metric(
    "🔋 Storan Bateri",
    f"{paras_bateri_pct}%",
    f"{tenaga_bateri_kwh} / {kapasiti_bateri_kwh} kWh",
)
col4.metric(
    "💰 Penjimatan Semasa",
    f"RM {penjimatan_sejam_rm}/jam",
    f"-{karbon_dijimatkan_kg} kg CO₂",
)
col5.metric(
    "🛡️ Kestabilan Grid",
    f"{skor_kestabilan}/100",
    f"{nisbah_hijau_pct}% tenaga hijau",
)

st.progress(skor_kestabilan / 100, text=f"Indeks Kesihatan & Daya Tahan Grid Mikro ({jam_simulasi:02d}:00)")

st.divider()

# --- 24-HOUR GRID & BESS PROFILE ---
st.subheader(f"📊 Profil Operasi Grid & Storan 24 Jam — {lokasi}")

jam_list = [f"{i:02d}:00" for i in range(24)]
rng = np.random.default_rng(42)

profil_solar = [
    round(
        max(0.0, float(np.sin((i - 6) * np.pi / 12)))
        * kapasiti_solar_maks
        * kecekapan_cuaca,
        1,
    )
    if 6 <= i <= 18
    else 0.0
    for i in range(24)
]
profil_beban = [
    round(
        max(
            50.0,
            beban_semasa_kw * (0.65 + 0.35 * float(np.sin((i - 8) * np.pi / 14)))
            + float(rng.integers(-20, 21)),
        ),
        1,
    )
    for i in range(24)
]

# Simulate battery SoC trajectory across 24 hours
soc_sim = float(paras_bateri_pct)
profil_soc = []
for i in range(24):
    profil_soc.append(round(soc_sim, 1))
    net_kw = profil_solar[i] - profil_beban[i]
    if net_kw > 0 and soc_sim < 95:
        delta_kwh = min(net_kw, 250.0) * 0.85
        soc_sim = min(95.0, soc_sim + (delta_kwh / kapasiti_bateri_kwh) * 100)
    elif net_kw < 0 and soc_sim > 15:
        delta_kwh = min(abs(net_kw), 250.0)
        soc_sim = max(15.0, soc_sim - (delta_kwh / kapasiti_bateri_kwh) * 100)

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(
    go.Scatter(
        x=jam_list,
        y=profil_solar,
        fill="tozeroy",
        name="Penjanaan Solar (kW)",
        line=dict(color="#F97316", width=2.5),
        fillcolor="rgba(249, 115, 22, 0.25)",
        hovertemplate="<b>%{x}</b><br>Solar: %{y} kW<extra></extra>",
    ),
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(
        x=jam_list,
        y=profil_beban,
        name="Permintaan Beban (kW)",
        line=dict(color="#6366F1", width=3),
        hovertemplate="<b>%{x}</b><br>Beban: %{y} kW<extra></extra>",
    ),
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(
        x=jam_list,
        y=profil_soc,
        name="Anggaran Bateri SoC (%)",
        line=dict(color="#14B8A6", width=2.2, dash="dot"),
        hovertemplate="<b>%{x}</b><br>Bateri SoC: %{y}%<extra></extra>",
    ),
    secondary_y=True,
)
fig.add_vline(
    x=jam_simulasi,
    line_width=1.5,
    line_dash="dash",
    line_color="#EC4899",
    annotation_text=f"Semasa ({jam_simulasi:02d}:00)",
    annotation_position="top left",
)

fig.update_layout(
    height=390,
    hovermode="x unified",
    margin=dict(l=20, r=20, t=30, b=20),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
fig.update_yaxes(title_text="Kuasa (kW)", secondary_y=False)
fig.update_yaxes(title_text="Paras Bateri (%)", range=[0, 105], secondary_y=True)
st.plotly_chart(fig, use_container_width=True)

st.divider()


def jalankan_keputusan_ai(baki_kw: float, bateri_pct: int, jam_ops: int) -> dict:
    if baki_kw > 0 and bateri_pct < 90:
        kuasa_tindakan = round(min(baki_kw, 250.0), 1)
        return {
            "tindakan": "CAJ BATERI",
            "mod_iot": "CHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
            "keyakinan": "96.4%",
            "sebab": (
                f"Pada jam {jam_ops:02d}:00, penjanaan solar melebihi permintaan beban sebanyak {baki_kw} kW. "
                f"AI mengarahkan {kuasa_tindakan} kW ke sistem simpanan bateri (BESS) "
                f"untuk menyerap lebihan tenaga dan menstabilkan voltan grid mikro."
            ),
            "ramalan": (
                "Teruskan pengecasan sehingga paras bateri mencapai 90% atau "
                "sinaran suria menurun pada lewat petang."
            ),
        }
    if baki_kw < 0 and bateri_pct > 20:
        kuasa_tindakan = round(min(abs(baki_kw), 250.0), 1)
        return {
            "tindakan": "NYAHCAS BATERI KE GRID",
            "mod_iot": "DISCHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
            "keyakinan": "94.8%",
            "sebab": (
                f"Pada jam {jam_ops:02d}:00, permintaan beban melebihi penjanaan solar sebanyak {abs(baki_kw)} kW. "
                f"Bateri berada pada {bateri_pct}% (>20%) dan mampu menyalurkan {kuasa_tindakan} kW "
                f"bagi mengurangkan pergantungan kepada grid utama."
            ),
            "ramalan": (
                "Pantau paras bateri agar tidak turun di bawah ambang perlindungan 20% "
                "dan bersedia beralih ke mod import jika defisit berterusan."
            ),
        }

    kuasa_tindakan = round(max(0.0, abs(baki_kw)), 1)
    return {
        "tindakan": "IMPORT KUASA GRID UTAMA",
        "mod_iot": "GRID_IMPORT",
        "kuasa_kw": kuasa_tindakan,
        "keyakinan": "97.9%",
        "sebab": (
            f"Pada jam {jam_ops:02d}:00, imbangan tenaga semasa ialah {baki_kw:+.1f} kW dengan paras bateri "
            f"pada {bateri_pct}%. AI mengarahkan import tenaga dari grid utama "
            f"bagi menjamin kebolehpercayaan bekalan dan mengelakkan gangguan."
        ),
        "ramalan": (
            "Sediakan sistem untuk pengecasan semula sebaik sahaja penjanaan solar "
            "meningkat atau baki tenaga kembali positif."
        ),
    }


# --- AUTONOMOUS AI AGENT CONTROL CENTER ---
st.subheader("🤖 Pusat Kawalan Autonomi AI Agent")
col_kiri, col_kanan = st.columns([1.35, 1])

if "riwayat_log" not in st.session_state:
    st.session_state["riwayat_log"] = []

with col_kiri:
    b1, b2 = st.columns([3, 1])
    with b1:
        aktfikan = st.button(
            "🚀 Aktifkan AI Agent & Laksana Pengoptimuman Grid",
            type="primary",
            use_container_width=True,
        )
    with b2:
        if st.button("🗑️ Kosong Log", use_container_width=True):
            st.session_state["riwayat_log"] = []
            st.session_state.pop("keputusan_ai", None)
            st.session_state.pop("log_terkini", None)
            st.rerun()

    if aktfikan:
        keputusan = jalankan_keputusan_ai(baki_tenaga_kw, paras_bateri_pct, jam_simulasi)
        st.session_state["keputusan_ai"] = keputusan
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "jam_simulasi": f"{jam_simulasi:02d}:00",
            "zon": lokasi,
            "cuaca": cuaca,
            "tindakan": keputusan["tindakan"],
            "mod_iot": keputusan["mod_iot"],
            "kuasa_kw": keputusan["kuasa_kw"],
            "bateri_pct": paras_bateri_pct,
            "baki_grid_kw": baki_tenaga_kw,
            "status_mod": "AUTONOMOUS_ACTIVE",
        }
        st.session_state["log_terkini"] = log_entry
        st.session_state["riwayat_log"].insert(0, log_entry)

    if "keputusan_ai" in st.session_state:
        k = st.session_state["keputusan_ai"]
        st.markdown(
            f'<span class="status-badge">● AUTONOMOUS DECISION READY</span>'
            f'<span class="mode-pill">CONFIDENCE: {k["keyakinan"]}</span>',
            unsafe_allow_html=True,
        )
        st.success(f"Keputusan Autonomi Dilaksanakan: **[{k['tindakan']}]**")
        st.markdown(
            f"""
            * **Tindakan Kuasa:** `{k['kuasa_kw']} kW`
            * **Analisis Kejuruteraan AI:** {k['sebab']}
            * **Pelan 2 Jam Seterusnya:** {k['ramalan']}
            """
        )
    else:
        st.info(
            "Tekan butang di atas atau pilih senario pantas di sebelah kiri untuk menjalankan penilaian autonomi AI."
        )

with col_kanan:
    st.markdown("**📡 Log Telemetri Perkakasan (IoT JSON)**")
    if "log_terkini" in st.session_state:
        st.json(st.session_state["log_terkini"])
        st.download_button(
            "⬇️ Muat Turun Telemetri JSON",
            data=json.dumps(st.session_state["log_terkini"], indent=2),
            file_name="sarawak_vpp_telemetry.json",
            mime="application/json",
            use_container_width=True,
        )
    else:
        st.info("Menunggu isyarat kawalan IoT daripada AI Agent.")

# --- AUDIT TRAIL ---
if st.session_state["riwayat_log"]:
    st.divider()
    st.subheader("📜 Rekod Keputusan & Telemetri Terkini")
    df_log = pd.DataFrame(st.session_state["riwayat_log"])
    st.dataframe(df_log, use_container_width=True, hide_index=True)
