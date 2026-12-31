from datetime import datetime
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
   page_title="Sarawak VPP AI Agent", page_icon="⚡", layout="wide"
)
st.title("⚡ Sarawak Virtual Power Plant (VPP)-Autonomous AI Agent")
st.markdown(
   "**Sistem Pengurusan Gird Mikro Pintar & Pengoptimuman Tenaga Hijau**"
   "(Selari dengan PCDS 2030)"
)
st.divider()
# ---PANEL KAWALAN SISI---
st.sidebar.header("⚙️ Parameter Lokasi & Grid")
lokasi=st.sidebar.selectbox(
   "Zon Grid Sarawwak",
   [
     "Sibu (Komuniti & Komersial)",
     "Kuching (Zon Perindustrian Sama Jaya)",
     "Bintulu (Hab Tenaga)",
     "Luar Bandar (Grid Mikro Solar)",
   ]
)
cuaca = st.sidebar.select_slider(
   "Ramalan Cuaca Semasa",
   options=["Hujan Lebat", "Mendung", "Separa Cerah", "Cerah Terik"],
   value="Cerah Terik",
)
kapasiti_bateri_kwh = st.sidebar.number_input(
   "Kapasiti Maksimum Baterri (kWh)", value=1000, step=100
)
paras_bateri_pct = st.sidebar.slideer(
   "Paras Caj Bateri Semasa (%)", 5, 100, 60
)
beban_semasa_kw = st.sidebar.slider(
   "Permintaan Beban Semasa (kW)", 100, 800, 420
)
# --- ENJIN SIMULASI TENAGA ---
faktor_cuaca = {
   "Hujan Lebat": 0.15,
   "Mendung": 0.45,
   "Separa Cerah": 0.75,
   "Cerah Terik": 1.0,
}
kapasiti_solar_maks = 650
penjanaan_solar_kw = round(kapasiti_solar_maks * faktor_cuaca[cuaca], 1)
baki_tenaga_kw = round(penjanaan_solar_kw - beban_semasa_kw, 1)
tenaga_bateri_kwh = round((paras_bateri_pct / 100) * kapasiti_bateri_kwh, 1)

tarif_rm_per_kwh = 0.35
faktor_karbon_kg_per_kwh = 0.65
penjimatan_sejam_rm = round(
   min(penjanaan_solar_kw, beban_semasa_kw) * traif_rm_per_kwh, 2
)
karbon_dijimatkan_kg = round(
   min(penjanaan_solar_kw, beban_semasa_kw) * faktor_karbon_kg_per_kwh, 1
)
#--- PAPARAN METRIK ---
col1, col2, col3, col4 = st.columns(4)
col1.metric(
   "☀️ Penjanaan Solar",
   f"{penjanaan_solar_kw} kW",
   f"{int(faktor_cuaca[cuaca]*100)}% kecekapan",
)
col2.metric(
   "🏭 Permintaan Beban",
   f"{beban_semasa_kw} kW",
   f"{baki_tenaga_kw} kW Imbangan",
)
col3.metric(
  "🔋 Storan Bateri", f"{paras_bateri_pct}%", f"{tenaga_bateri_kwh} kWh"
)
col4.metric(
   "💰 Penjimatan Semasa",
   f"RM {penjimatan_sejam_rm}/jam",
   f"-{karbon_diijimatkan_kg} kg CO²",
)
# --- GRAF 24 JAM ---
st.subheader(f"📊 Profit Operasi Grid 24 Jam - {lokasi}")
jam = [f"{i:02d}:00" for i in range(24)]
np.random.seed(42)
profit_solar = [
    round(
        max(0, np.sin((i - 6) * np.pi / 12))
        * kapasiti_solar_maks
        *faktor_cuaca[cuaca],
        1,
    )
    if 6 <= i <= 18
    else 0
    for i in range(24)
]
profil_beban = [
    round(
        beban_semasa_kw * (0.6 + 0.4 * np.sin((i - 8) * np.pi / 14 ))
        + np.ramdom.randint(-20, 20),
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
        line=dict(colour="#F59E0B"),
        )
    )
fig.add_trace(
    go.scatter(
        x=jam,
        y=profil_beban,
        name="Permintaan Beban (kW)",
        line=dict(color="#3B82F6",width=3),
        )
    )
fig.update_layout(
    height=350,
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis_title="Masa (24 Jam)",
    yaxis_title="Kuasa (kW)",
    )
st.plotly_chart(fig, use_container_width=True)

 # --- PUSAT KAWALAN AI AGENT AUTONOMI (TANPA API KEY) ---
st.subheader("🤖 Pusat Kawalan Autonomi AI Agent")
col_kiri, col_kanan = st.columns([2, 1])
with col_kiri:
 if st.button(
       "🚀 aktifkan AI Agent & Laksana Pengoptimuman Grid",
       type="primary",
       use_container_width=True,
):
   if baki_tenaga_kw > 0 and paras_bateri_pct < 90:
       status = "[CAJ BATERI]"
       kuasa_tindakan = min(baki_tenaga_kw, 250)
       sebab = (
           f"Penjanaan solar melebih permintaan sebanyak {baki_tenaga_kW}."
           f" Sistem mengarahkan {kuasa_tindakan} kW untuk mengecas bateri"
           " komuniti bagi mengelakkan pembaziran tenaga dan menstabilkan"
           "voltan grid."
       )
       ramalam = (
           "Kekalkan mod pengecasan sehingga paras bateri meecapai 90% atau"
           " cuaca berubah menjadi mendung."
     )
   elif baki_tenaga_kw < 0 and paras_bateri_pct > 20:
     status = "[NYAHCAS BATERI KE GRID]"
     kuasa_tindakan =  abs(baki_tenaga_kw)
     sebab = (
           f"Permintaan beban melebihi penjanaan solar sebanyak {kuasa_tindakan}"
           " kW. Bateri mempunyai kapasiti mencukupi untuk menampung defisit"
           " ini secara automatik tanpa membeli tenaga mahal daripada gridd"
           " utama."
          )
    else:
       status = "[IMPORT KUASA  GRID UTAMA]"
       kuasa_tindakan = max(0, abs(baki_tenaga_kw))
       sebab = (
           "Penjanaan solar rendah dan paras bateri berada pada tahap"
           " perlindungan minimum (≤20%). AI mengarahkan import tenaga dari"
           " grid utama Sarawak Energy untuk mengelakkan gangguan bekalan'
           " (blackout)."
           ) 
           ramalan = (
               "Sediakan sistem untuk pengecasan semula sebaik sahaja sinaran solar"
               "meningkat"
               )
          st.successs(f"✔️ Keputusan Autonomi Dilaksanakan: **{status}**")
          st.markdown(f"""
              * **Tindakan kuasa:** '{kuasa_tindakan} kW'
              * **Analisis Kejuruteraan AI:**
              * **Pelan 2 Jam Seterusnya:** {ramalan}
              """)
           st.session_state["log_terkini"] = {
               "masa": datetime.now().strftime("%H:%M:&S),
               "zon": lokasi'
               "tindakan": status,
               "kuasa_kw": kuasa_tindakan,
               "bateri_pct": paras_bateri_pct,
               "status_mod": "AUTONOMOUS_ACTIVE",
               }
   with col_kanan:
      st.markdown("**📡 Log Telemetri Perkakasan (IoT JSON)**")
      if "log_terkini" in st.session_state:
        st.json(st.session_state["log_terkini"])
      else:
        st.info("Tekan butang pengoptimuman untuk menjana isyarat kawalan IoT.")

    
    
