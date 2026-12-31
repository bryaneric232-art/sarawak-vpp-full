from datetime import datetime
import numpy as np
import plotly.graph_objects as go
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
        .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
        [data-testid="stMetricValue"] {font-size: 1.6rem; font-weight: 700;}
        .status-badge {
            display: inline-block;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            background-color: rgba(16, 185, 129, 0.15);
            color: #10B981;
            border: 1px solid rgba(16, 185, 129, 0.35);
            margin-bottom: 0.75rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- HEADER ---
st.title("⚡ Sarawak Virtual Power Plant (VPP) — Autonomous AI Agent")
st.caption(
    "Sistem Pengurusan Grid Mikro Pintar & Pengoptimuman Tenaga Hijau · Selaras dengan PCDS 2030"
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
    )
    cuaca = st.select_slider(
        "Ramalan Cuaca Semasa",
        options=["Hujan Lebat", "Mendung", "Separa Cerah", "Cerah Terik"],
        value="Cerah Terik",
    )
    kapasiti_solar_maks = st.slider(
        "Kapasiti Maksimum Solar (kW)", 200, 1500, 650, step=50
    )
    kapasiti_bateri_kwh = st.number_input(
        "Kapasiti Maksimum Bateri (kWh)", min_value=100, max_value=10000, value=1000, step=100
    )
    paras_bateri_pct = st.slider(
        "Paras Caj Bateri Semasa (%)", 5, 100, 60
    )
    beban_semasa_kw = st.slider(
        "Permintaan Beban Semasa (kW)", 100, 800, 420
    )

# --- ENERGY SIMULATION ENGINE ---
faktor_cuaca = {
    "Hujan Lebat": 0.15,
    "Mendung": 0.45,
    "Separa Cerah": 0.75,
    "Cerah Terik": 1.0,
}

kecekapan_cuaca = faktor_cuaca[cuaca]
penjanaan_solar_kw = round(kapasiti_solar_maks * kecekapan_cuaca, 1)
baki_tenaga_kw = round(penjanaan_solar_kw - beban_semasa_kw, 1)
tenaga_bateri_kwh = round((paras_bateri_pct / 100) * kapasiti_bateri_kwh, 1)

tarif_rm_per_kwh = 0.35
faktor_karbon_kg_per_kwh = 0.65
tenaga_hijau_digunakan_kw = min(penjanaan_solar_kw, beban_semasa_kw)
penjimatan_sejam_rm = round(tenaga_hijau_digunakan_kw * tarif_rm_per_kwh, 2)
karbon_dijimatkan_kg = round(tenaga_hijau_digunakan_kw * faktor_karbon_kg_per_kwh, 1)

# --- METRICS ROW ---
col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "☀️ Penjanaan Solar",
    f"{penjanaan_solar_kw} kW",
    f"{int(kecekapan_cuaca * 100)}% kecekapan cuaca",
)
col2.metric(
    "🏭 Permintaan Beban",
    f"{beban_semasa_kw} kW",
    f"{baki_tenaga_kw:+.1f} kW imbangan",
    delta_color="normal" if baki_tenaga_kw >= 0 else "off",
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

st.divider()

# --- 24-HOUR GRID PROFILE ---
st.subheader(f"📊 Profil Operasi Grid 24 Jam — {lokasi}")

jam = [f"{i:02d}:00" for i in range(24)]
rng = np.random.default_rng(42)

profil_solar = [
    round(
        max(0.0, np.sin((i - 6) * np.pi / 12))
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
            beban_semasa_kw * (0.65 + 0.35 * np.sin((i - 8) * np.pi / 14))
            + float(rng.integers(-20, 21)),
        ),
        1,
    )
    for i in range(24)
]

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=jam,
        y=profil_solar,
        fill="tozeroy",
        name="Penjanaan Solar (kW)",
        line=dict(color="#F59E0B", width=2.5),
        fillcolor="rgba(245, 158, 11, 0.22)",
        hovertemplate="<b>%{x}</b><br>Solar: %{y} kW<extra></extra>",
    )
)
fig.add_trace(
    go.Scatter(
        x=jam,
        y=profil_beban,
        name="Permintaan Beban (kW)",
        line=dict(color="#38BDF8", width=3),
        hovertemplate="<b>%{x}</b><br>Beban: %{y} kW<extra></extra>",
    )
)
fig.update_layout(
    height=360,
    hovermode="x unified",
    margin=dict(l=20, r=20, t=25, b=20),
    xaxis_title="Masa (24 Jam)",
    yaxis_title="Kuasa (kW)",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig, use_container_width=True)

st.divider()


def jalankan_keputusan_ai(baki_kw: float, bateri_pct: int) -> dict:
    if baki_kw > 0 and bateri_pct < 90:
        kuasa_tindakan = round(min(baki_kw, 250.0), 1)
        return {
            "tindakan": "CAJ BATERI",
            "mod_iot": "CHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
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
        kuasa_tindakan = round(abs(baki_kw), 1)
        return {
            "tindakan": "NYAHCAS BATERI KE GRID",
            "mod_iot": "DISCHARGE_BESS",
            "kuasa_kw": kuasa_tindakan,
            "sebab": (
                f"Permintaan beban melebihi penjanaan solar sebanyak {kuasa_tindakan} kW. "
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


# --- AUTONOMOUS AI AGENT CONTROL CENTER ---
st.subheader("🤖 Pusat Kawalan Autonomi AI Agent")
col_kiri, col_kanan = st.columns([1.4, 1])

with col_kiri:
    if st.button(
        "🚀 Aktifkan AI Agent & Laksana Pengoptimuman Grid",
        type="primary",
        use_container_width=True,
    ):
        keputusan = jalankan_keputusan_ai(baki_tenaga_kw, paras_bateri_pct)
        st.session_state["keputusan_ai"] = keputusan
        st.session_state["log_terkini"] = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "zon": lokasi,
            "cuaca": cuaca,
            "tindakan": keputusan["tindakan"],
            "mod_iot": keputusan["mod_iot"],
            "kuasa_kw": keputusan["kuasa_kw"],
            "bateri_pct": paras_bateri_pct,
            "baki_grid_kw": baki_tenaga_kw,
            "status_mod": "AUTONOMOUS_ACTIVE",
        }

    if "keputusan_ai" in st.session_state:
        k = st.session_state["keputusan_ai"]
        st.markdown('<span class="status-badge">● AUTONOMOUS DECISION READY</span>', unsafe_allow_html=True)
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
            "Tekan butang di atas untuk menjalankan penilaian autonomi AI berdasarkan "
            "parameter grid semasa."
        )

with col_kanan:
    st.markdown("**📡 Log Telemetri Perkakasan (IoT JSON)**")
    if "log_terkini" in st.session_state:
        st.json(st.session_state["log_terkini"])
    else:
        st.info("Menunggu isyarat kawalan IoT daripada AI Agent.")
