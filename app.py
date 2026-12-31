from datetime import datetime, timedelta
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

# --- CUSTOM STYLING ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Space Grotesk', sans-serif;
        }
        code, pre, [data-testid="stMetricValue"] {
            font-family: 'JetBrains Mono', monospace !important;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.55rem;
            font-weight: 700;
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(15, 23, 42, 0.75), rgba(30, 41, 59, 0.45));
            border: 1px solid rgba(56, 189, 248, 0.22);
            border-radius: 14px;
            padding: 0.85rem 1rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
        }
        .hero-banner {
            background: radial-gradient(circle at top left, rgba(16, 185, 129, 0.18), transparent 45%),
                        radial-gradient(circle at top right, rgba(56, 189, 248, 0.18), transparent 45%),
                        rgba(15, 23, 42, 0.7);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background-color: rgba(16, 185, 129, 0.14);
            color: #34D399;
            border: 1px solid rgba(16, 185, 129, 0.35);
            margin-bottom: 0.65rem;
        }
        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #10B981;
            box-shadow: 0 0 10px #10B981;
            animation: pulse 1.8s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(0.95); opacity: 1; }
            70% { transform: scale(1.35); opacity: 0.45; }
            100% { transform: scale(0.95); opacity: 1; }
        }
        .flow-card {
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 14px;
            padding: 1rem;
            text-align: center;
        }
        .flow-node {
            font-weight: 700;
            font-size: 0.95rem;
            padding: 0.45rem 0.75rem;
            border-radius: 10px;
            display: inline-block;
            background: rgba(30, 41, 59, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.25);
        }
        .flow-arrow {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.85rem;
            font-weight: 700;
            color: #38BDF8;
            margin: 0.35rem 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- SESSION STATE INIT ---
if "sim_hour" not in st.session_state:
    st.session_state["sim_hour"] = 12
if "battery_pct" not in st.session_state:
    st.session_state["battery_pct"] = 60
if "history_log" not in st.session_state:
    st.session_state["history_log"] = []


def apply_preset(preset_name: str):
    presets = {
        "☀️ Cerah Puncak (Sibu)": {
            "lokasi": "Sibu (Komuniti & Komersial)",
            "cuaca": "Cerah Terik",
            "solar_max": 850,
            "bateri_kwh": 1200,
            "bateri_pct": 65,
            "beban_kw": 480,
            "jam": 13,
        },
        "🌧️ Hujan Lebat Monsun": {
            "lokasi": "Luar Bandar (Grid Mikro Solar)",
            "cuaca": "Hujan Lebat",
            "solar_max": 650,
            "bateri_kwh": 1000,
            "bateri_pct": 75,
            "beban_kw": 360,
            "jam": 15,
        },
        "🏭 Beban Tinggi Sama Jaya": {
            "lokasi": "Kuching (Zon Perindustrian Sama Jaya)",
            "cuaca": "Separa Cerah",
            "solar_max": 1200,
            "bateri_kwh": 2500,
            "bateri_pct": 45,
            "beban_kw": 740,
            "jam": 16,
        },
    }
    p = presets[preset_name]
    st.session_state["lokasi_sel"] = p["lokasi"]
    st.session_state["cuaca_sel"] = p["cuaca"]
    st.session_state["solar_max_sel"] = p["solar_max"]
    st.session_state["bateri_kwh_sel"] = p["bateri_kwh"]
    st.session_state["battery_pct"] = p["bateri_pct"]
    st.session_state["beban_sel"] = p["beban_kw"]
    st.session_state["sim_hour"] = p["jam"]


# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-banner">
        <div class="status-badge">
            <span class="pulse-dot"></span>
            SARAWAK MICROGRID VPP · ONLINE (50.00 Hz)
        </div>
        <h2 style="margin:0; font-weight:700;">⚡ Sarawak Virtual Power Plant (VPP) — Autonomous AI Agent</h2>
        <p style="margin:0.35rem 0 0 0; color:#94A3B8; font-size:0.95rem;">
            Sistem Pengurusan Grid Mikro Pintar &amp; Pengoptimuman Tenaga Hijau · Selaras dengan <strong>PCDS 2030</strong>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- QUICK SCENARIO PRESETS ---
p_col1, p_col2, p_col3, p_col4 = st.columns([1.2, 1.2, 1.2, 1.4])
with p_col1:
    if st.button("☀️ Cerah Puncak (Sibu)", use_container_width=True):
        apply_preset("☀️ Cerah Puncak (Sibu)")
        st.rerun()
with p_col2:
    if st.button("🌧️ Hujan Lebat Monsun", use_container_width=True):
        apply_preset("🌧️ Hujan Lebat Monsun")
        st.rerun()
with p_col3:
    if st.button("🏭 Beban Tinggi Sama Jaya", use_container_width=True):
        apply_preset("🏭 Beban Tinggi Sama Jaya")
        st.rerun()
with p_col4:
    st.session_state["sim_hour"] = st.select_slider(
        "🕒 Jam Simulasi (00:00 – 23:00)",
        options=list(range(24)),
        value=st.session_state["sim_hour"],
        format_func=lambda h: f"{h:02d}:00",
    )

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("⚙️ Parameter Lokasi & Grid")
    lokasi = st.selectbox(
        "Zon Grid Sarawak",
        [
            "Sibu (Komuniti & Komersial)",
            "Kuching (Zon Perindustrian Sama Jaya)",
            "Bintulu (Hab Tenaga)",
            "Luar Bandar (Grid Mikro Solar)",
        ],
        key="lokasi_sel",
    )
    cuaca = st.select_slider(
        "Ramalan Cuaca Semasa",
        options=["Hujan Lebat", "Mendung", "Separa Cerah", "Cerah Terik"],
        key="cuaca_sel" if "cuaca_sel" in st.session_state else None,
        value=st.session_state.get("cuaca_sel", "Cerah Terik"),
    )
    kapasiti_solar_maks = st.slider(
        "Kapasiti Maksimum Solar (kW)",
        200,
        1500,
        st.session_state.get("solar_max_sel", 650),
        step=50,
    )
    kapasiti_bateri_kwh = st.number_input(
        "Kapasiti Maksimum Bateri (kWh)",
        min_value=100,
        max_value=10000,
        value=st.session_state.get("bateri_kwh_sel", 1000),
        step=100,
    )
    paras_bateri_pct = st.slider(
        "Paras Caj Bateri Semasa (%)",
        5,
        100,
        st.session_state["battery_pct"],
    )
    st.session_state["battery_pct"] = paras_bateri_pct

    beban_semasa_kw = st.slider(
        "Permintaan Beban Semasa (kW)",
        100,
        800,
        st.session_state.get("beban_sel", 420),
    )

# --- ENERGY SIMULATION ENGINE ---
faktor_cuaca = {
    "Hujan Lebat": 0.15,
    "Mendung": 0.45,
    "Separa Cerah": 0.75,
    "Cerah Terik": 1.0,
}

jam_semasa = st.session_state["sim_hour"]
kecekapan_cuaca = faktor_cuaca[cuaca]
faktor_suria_jam = max(0.0, float(np.sin((jam_semasa - 6) * np.pi / 12))) if 6 <= jam_semasa <= 18 else 0.0
penjanaan_solar_kw = round(kapasiti_solar_maks * kecekapan_cuaca * faktor_suria_jam, 1)

faktor_beban_jam = 0.65 + 0.35 * float(np.sin((jam_semasa - 8) * np.pi / 14))
beban_aktif_kw = round(max(50.0, beban_semasa_kw * faktor_beban_jam), 1)

baki_tenaga_kw = round(penjanaan_solar_kw - beban_aktif_kw, 1)
tenaga_bateri_kwh = round((paras_bateri_pct / 100) * kapasiti_bateri_kwh, 1)

tarif_rm_per_kwh = 0.35
faktor_karbon_kg_per_kwh = 0.65
tenaga_hijau_digunakan_kw = min(penjanaan_solar_kw, beban_aktif_kw)
penjimatan_sejam_rm = round(tenaga_hijau_digunakan_kw * tarif_rm_per_kwh, 2)
karbon_dijimatkan_kg = round(tenaga_hijau_digunakan_kw * faktor_karbon_kg_per_kwh, 1)

# --- METRICS ROW ---
col1, col2, col3, col4 = st.columns(4)
col1.metric(
    f"☀️ Penjanaan Solar ({jam_semasa:02d}:00)",
    f"{penjanaan_solar_kw} kW",
    f"{int(kecekapan_cuaca * faktor_suria_jam * 100)}% output efektif",
)
col2.metric(
    "🏭 Permintaan Beban",
    f"{beban_aktif_kw} kW",
    f"{baki_tenaga_kw:+.1f} kW imbangan",
    delta_color="normal" if baki_tenaga_kw >= 0 else "inverse",
)
col3.metric(
    "🔋 Storan Bateri (BESS)",
    f"{paras_bateri_pct}%",
    f"{tenaga_bateri_kwh} / {kapasiti_bateri_kwh} kWh",
)
col4.metric(
    "💰 Penjimatan Hijau",
    f"RM {penjimatan_sejam_rm}/jam",
    f"-{karbon_dijimatkan_kg} kg CO₂",
)

st.divider()

# --- 24-HOUR GRID PROFILE ---
st.subheader(f"📊 Profil Operasi Grid 24 Jam — {lokasi}")

jam = [f"{i:02d}:00" for i in range(24)]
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

# Simulated SOC trajectory across 24 hours
soc_sim = []
curr_soc = float(paras_bateri_pct)
for s_kw, l_kw in zip(profil_solar, profil_beban):
    delta_kwh = s_kw - l_kw
    curr_soc = float(np.clip(curr_soc + (delta_kwh / max(kapasiti_bateri_kwh, 1)) * 100, 5, 100))
    soc_sim.append(round(curr_soc, 1))

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(
    go.Scatter(
        x=jam,
        y=profil_solar,
        fill="tozeroy",
        name="Penjanaan Solar (kW)",
        line=dict(color="#F59E0B", width=2.5),
        fillcolor="rgba(245, 158, 11, 0.22)",
        hovertemplate="<b>%{x}</b><br>Solar: %{y} kW<extra></extra>",
    ),
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(
        x=jam,
        y=profil_beban,
        name="Permintaan Beban (kW)",
        line=dict(color="#38BDF8", width=3),
        hovertemplate="<b>%{x}</b><br>Beban: %{y} kW<extra></extra>",
    ),
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(
        x=jam,
        y=soc_sim,
        name="Anggaran Caj Bateri (%)",
        line=dict(color="#10B981", width=2, dash="dot"),
        hovertemplate="<b>%{x}</b><br>Bateri: %{y}%<extra></extra>",
    ),
    secondary_y=True,
)
fig.add_vline(
    x=jam[jam_semasa],
    line_width=2,
    line_dash="dash",
    line_color="#F43F5E",
    annotation_text=f"Jam Aktif ({jam[jam_semasa]})",
    annotation_position="top left",
)

fig.update_layout(
    height=380,
    hovermode="x unified",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(15, 23, 42, 0.35)",
    margin=dict(l=20, r=20, t=30, b=20),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
fig.update_yaxes(title_text="Kuasa (kW)", secondary_y=False, gridcolor="rgba(148,163,184,0.12)")
fig.update_yaxes(title_text="Bateri (%)", range=[0, 105], secondary_y=True, showgrid=False)
fig.update_xaxes(title_text="Masa (24 Jam)", gridcolor="rgba(148,163,184,0.12)")

st.plotly_chart(fig, use_container_width=True)

st.divider()


def jalankan_keputusan_ai(baki_kw: float, bateri_pct: int) -> dict:
    if baki_kw > 0 and bateri_pct < 90:
        kuasa_tindakan = round(min(baki_kw, 250.0), 1)
        return {
            "tindakan": "CAJ BATERI",
            "mod_iot": "CHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
            "aliran": f"☀️ Solar ({penjanaan_solar_kw} kW) ──▶ 🔋 BESS (+{kuasa_tindakan} kW)",
            "sebab": (
                f"Penjanaan solar melebihi permintaan beban sebanyak {baki_kw} kW. "
                f"Sistem mengarahkan {kuasa_tindakan} kW ke sistem simpanan bateri "
                f"untuk mengurangkan limpahan tenaga dan menstabilkan voltan grid mikro."
            ),
            "ramalan": (
                "Teruskan pengecasan sehingga paras bateri mencapai 90% atau "
                "sinaran suria menurun pada lewat petang."
            ),
        }
    if baki_kw < 0 and bateri_pct > 20:
        kuasa_tindakan = round(min(abs(baki_kw), 300.0), 1)
        return {
            "tindakan": "NYAHCAS BATERI KE GRID",
            "mod_iot": "DISCHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
            "aliran": f"🔋 BESS (-{kuasa_tindakan} kW) ──▶ 🏭 Beban ({beban_aktif_kw} kW)",
            "sebab": (
                f"Permintaan beban melebihi penjanaan solar sebanyak {abs(baki_kw):.1f} kW. "
                f"Bateri mempunyai simpanan mencukupi (>20%) untuk menampung defisit "
                f"secara automatik bagi mengurangkan pergantungan kepada grid utama."
            ),
            "ramalan": (
                "Pantau paras bateri agar tidak turun di bawah ambang perlindungan 20% "
                "dan bersedia beralih ke mod import jika beban terus meningkat."
            ),
        }

    kuasa_tindakan = round(max(0.0, abs(baki_kw)), 1)
    return {
        "tindakan": "IMPORT KUASA GRID UTAMA",
        "mod_iot": "GRID_IMPORT",
        "kuasa_kw": kuasa_tindakan,
        "aliran": f"⚡ Grid Utama (+{kuasa_tindakan} kW) ──▶ 🏭 Beban ({beban_aktif_kw} kW)",
        "sebab": (
            f"Imbangan tenaga semasa ialah {baki_kw:+.1f} kW dengan paras bateri "
            f"pada {bateri_pct}%. AI mengarahkan import tenaga dari grid utama "
            f"bagi menjamin kebolehpercayaan bekalan dan mengelakkan gangguan."
        ),
        "ramalan": (
            "Sediakan sistem untuk pengecasan semula sebaik sahaja penjanaan solar "
            "meningkat atau baki tenaga kembali positif."
        ),
    }


def catat_keputusan(keputusan: dict, jam_idx: int):
    st.session_state["keputusan_ai"] = keputusan
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sim_jam": f"{jam_idx:02d}:00",
        "zon": lokasi,
        "cuaca": cuaca,
        "tindakan": keputusan["tindakan"],
        "mod_iot": keputusan["mod_iot"],
        "kuasa_kw": keputusan["kuasa_kw"],
        "bateri_pct": st.session_state["battery_pct"],
        "baki_grid_kw": baki_tenaga_kw,
        "status_mod": "AUTONOMOUS_ACTIVE",
    }
    st.session_state["log_terkini"] = log_entry
    st.session_state["history_log"].append(log_entry)


# --- AUTONOMOUS AI AGENT CONTROL CENTER ---
st.subheader("🤖 Pusat Kawalan Autonomi AI Agent")
col_kiri, col_kanan = st.columns([1.45, 1])

with col_kiri:
    b_col1, b_col2 = st.columns([1.4, 1])
    with b_col1:
        if st.button(
            "🚀 Aktifkan AI Agent & Laksana Pengoptimuman",
            type="primary",
            use_container_width=True,
        ):
            keputusan = jalankan_keputusan_ai(baki_tenaga_kw, paras_bateri_pct)
            catat_keputusan(keputusan, jam_semasa)

    with b_col2:
        if st.button(
            "⏭️ Maju +1 Jam & Simulasi",
            use_container_width=True,
        ):
            keputusan = jalankan_keputusan_ai(baki_tenaga_kw, paras_bateri_pct)
            # Update battery SOC by 1 hour step
            if keputusan["mod_iot"] == "CHARGE_BESS":
                delta_pct = (keputusan["kuasa_kw"] / max(kapasiti_bateri_kwh, 1)) * 100
                st.session_state["battery_pct"] = int(np.clip(round(paras_bateri_pct + delta_pct), 5, 100))
            elif keputusan["mod_iot"] == "DISCHARGE_BESS":
                delta_pct = (keputusan["kuasa_kw"] / max(kapasiti_bateri_kwh, 1)) * 100
                st.session_state["battery_pct"] = int(np.clip(round(paras_bateri_pct - delta_pct), 5, 100))
            catat_keputusan(keputusan, jam_semasa)
            st.session_state["sim_hour"] = (jam_semasa + 1) % 24
            st.rerun()

    if "keputusan_ai" in st.session_state:
        k = st.session_state["keputusan_ai"]
        st.markdown(
            '<span class="status-badge"><span class="pulse-dot"></span>AUTONOMOUS DECISION READY</span>',
            unsafe_allow_html=True,
        )
        st.success(f"Keputusan Autonomi Dilaksanakan: **[{k['tindakan']}]**")
        st.markdown(
            f"""
            <div class="flow-card">
                <div class="flow-node">☀️ Solar: {penjanaan_solar_kw} kW</div>
                <div class="flow-arrow">{k['aliran']}</div>
                <div class="flow-node">🔋 BESS: {paras_bateri_pct}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("")
        st.markdown(
            f"""
            * **Tindakan Kuasa:** `{k['kuasa_kw']} kW`
            * **Analisis Kejuruteraan AI:** {k['sebab']}
            * **Pelan 2 Jam Seterusnya:** {k['ramalan']}
            """
        )
    else:
        st.info(
            "Tekan butang di atas untuk menjalankan penilaian autonomi AI berdasarkan "
            "parameter grid semasa."
        )

with col_kanan:
    st.markdown("**📡 Log Telemetri Perkakasan (IoT JSON)**")
    if "log_terkini" in st.session_state:
        st.json(st.session_state["log_terkini"])
        st.download_button(
            "⬇️ Muat Turun Log JSON",
            data=json.dumps(st.session_state["history_log"], indent=2),
            file_name="sarawak_vpp_telemetry.json",
            mime="application/json",
            use_container_width=True,
        )
    else:
        st.info("Menunggu isyarat kawalan IoT daripada AI Agent.")

# --- HISTORY LOG TABLE ---
if st.session_state["history_log"]:
    st.divider()
    st.subheader("📜 Sejarah Keputusan Autonomi Sesi Ini")
    df_log = pd.DataFrame(st.session_state["history_log"])
    st.dataframe(df_log, use_container_width=True, hide_index=True)
