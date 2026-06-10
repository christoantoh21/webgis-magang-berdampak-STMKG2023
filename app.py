import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import numpy as np
import datetime
import pytz  # Ditambahkan agar server cloud tetap menggunakan Waktu Indonesia (WIB)

# 1. KONFIGURASI HALAMAN
st.set_page_config(layout="wide", page_title="WebGIS Klimatologi Operasional BMKG")

# Custom CSS untuk mempercantik UI
st.markdown("""
    <style>
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 6px solid #1e88e5;
        box-shadow: 2px 2px 8px rgba(0,0,0,0.1);
    }
    .main-title {
        color: #0d47a1;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# 2. JUDUL UTAMA
st.markdown("<h1 class='main-title'>🌧️ Portal WebGIS & Analisis Klimatologi Jangka Panjang (31 Tahun)</h1>", unsafe_allow_html=True)
st.write("Analisis Variabilitas Spasial, Tren Historis Normal Iklim, dan Hari Tanpa Hujan (HTH) di Wilayah Kerja Balai Besar BMKG.")
st.markdown("---")

# 3. SIDEBAR (PANEL KONTROL)
st.sidebar.header("🎛️ Kontrol Wilayah & Parameter")

pilihan_balai = st.sidebar.selectbox(
    "Pilih Wilayah Analisis:",
    [
        "SELURUH INDONESIA (Skala Nasional)",
        "Balai Wilayah I - Medan (Sumatera)",
        "Balai Wilayah II - Ciputat (Jawa & Kalimantan Barat)",
        "Balai Wilayah III - Denpasar (Bali, NTB, NTT)",
        "Balai Wilayah IV - Makassar (Sulawesi)",
        "Balai Wilayah V - Jayapura (Maluku & Papua)"
    ]
)

# Daftar 10 parameter klimatologi operasional lengkap
parameter = st.sidebar.selectbox(
    "Pilih Parameter Iklim:", 
    [
        "Curah Hujan (CH)", 
        "Suhu Udara Rata-rata", 
        "Kelembaban Udara",
        "Hari Tanpa Hujan (HTH)",
        "Lama Penyinaran Matahari",
        "Kecepatan Angin",
        "Tekanan Udara",
        "Evapotranspirasi (ETP)",
        "Intensitas Radiasi Matahari",
        "Indeks Ultraviolet (UV)"
    ]
)

# Slider tahun utama observasi untuk peta spasial
tahun_terpilih = st.sidebar.slider("Pilih Tahun Observasi Peta:", 1995, 2026, 2026)

bulan_terpilih = st.sidebar.select_slider(
    "Pilih Bulan:", 
    options=['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
)

# 4. BASELINE DATABASE REGIONAL (Normal Iklim Lengkap + HTH)
balai_config = {
    "Balai Wilayah I - Medan (Sumatera)": {
        "center": [3.59, 98.67], "zoom": 6,
        "lat_range": np.arange(1.0, 5.5, 0.5), "lon_range": np.arange(96.0, 100.5, 0.5),
        "ch": [280, 250, 290, 310, 230, 180, 190, 240, 320, 350, 380, 300],
        "suhu": [26.1, 26.3, 26.5, 26.8, 27.0, 26.9, 26.6, 26.5, 26.3, 26.2, 26.0, 25.9],
        "hth": [3, 4, 3, 2, 5, 6, 6, 5, 3, 2, 1, 2],
        "lsd": [45, 50, 52, 55, 58, 60, 58, 55, 48, 42, 40, 43],
        "angin": [4.2, 4.5, 4.8, 4.0, 5.2, 5.5, 5.8, 5.6, 5.0, 4.6, 4.1, 4.3],
        "tekanan": [1010.5, 1010.2, 1009.8, 1009.5, 1009.9, 1010.4, 1011.0, 1011.2, 1011.5, 1011.0, 1010.6, 1010.8],
        "etp": [110, 115, 125, 130, 135, 140, 138, 132, 124, 118, 112, 108],
        "radiasi": [420, 440, 460, 480, 500, 510, 495, 475, 450, 410, 390, 405],
        "uv": [6, 7, 8, 9, 9, 8, 8, 9, 9, 8, 7, 6]
    },
    "Balai Wilayah II - Ciputat (Jawa & Kalimantan Barat)": {
        "center": [-6.31, 106.75], "zoom": 6,
        "lat_range": np.arange(-8.0, -5.5, 0.5), "lon_range": np.arange(105.0, 112.5, 0.5),
        "ch": [390, 340, 260, 200, 110, 60, 30, 20, 40, 110, 230, 320],
        "suhu": [26.7, 26.8, 27.1, 27.4, 27.5, 27.1, 26.8, 27.0, 27.4, 27.7, 27.2, 26.9],
        "hth": [1, 2, 4, 7, 14, 21, 25, 28, 26, 15, 6, 2],
        "lsd": [35, 40, 55, 65, 75, 82, 88, 90, 85, 70, 50, 38],
        "angin": [6.5, 6.2, 5.0, 4.5, 5.8, 7.0, 8.2, 8.5, 8.0, 6.8, 5.2, 6.0],
        "tekanan": [1009.8, 1009.5, 1009.9, 1010.2, 1010.8, 1011.5, 1012.2, 1012.5, 1012.0, 1011.1, 1010.3, 1010.0],
        "etp": [95, 102, 120, 138, 155, 168, 175, 182, 178, 150, 118, 100],
        "radiasi": [380, 410, 480, 550, 610, 650, 680, 700, 660, 570, 440, 395],
        "uv": [5, 6, 8, 10, 11, 11, 11, 11, 11, 9, 7, 5]
    },
    "Balai Wilayah III - Denpasar (Bali, NTB, NTT)": {
        "center": [-8.65, 115.22], "zoom": 6,
        "lat_range": np.arange(-10.0, -8.0, 0.4), "lon_range": np.arange(114.0, 121.0, 0.5),
        "ch": [320, 280, 210, 120, 50, 20, 5, 0, 10, 40, 150, 270],
        "suhu": [27.2, 27.3, 27.6, 28.0, 27.8, 27.1, 26.5, 26.7, 27.3, 28.2, 28.3, 27.6],
        "hth": [2, 3, 5, 10, 18, 25, 30, 31, 30, 22, 9, 4],
        "lsd": [40, 45, 60, 70, 80, 85, 92, 95, 90, 82, 65, 48],
        "angin": [7.0, 6.8, 5.5, 5.0, 6.5, 8.5, 9.8, 10.2, 9.5, 8.0, 6.0, 6.5],
        "tekanan": [1009.2, 1008.9, 1009.4, 1010.0, 1010.9, 1011.8, 1012.6, 1013.0, 1012.3, 1011.2, 1010.1, 1009.5],
        "etp": [105, 112, 130, 145, 165, 178, 188, 195, 190, 172, 135, 115],
        "radiasi": [410, 435, 510, 580, 640, 680, 710, 730, 700, 620, 500, 430],
        "uv": [6, 7, 9, 11, 11, 11, 11, 12, 12, 10, 8, 6]
    },
    "Balai Wilayah IV - Makassar (Sulawesi)": {
        "center": [-2.5, 120.0], "zoom": 6,
        "lat_range": np.arange(-5.0, -0.5, 0.5), "lon_range": np.arange(119.0, 123.0, 0.5),
        "ch": [420, 360, 280, 220, 150, 90, 55, 35, 45, 95, 210, 380],
        "suhu": [26.4, 26.6, 27.0, 27.3, 27.2, 26.9, 26.5, 26.8, 27.3, 27.8, 27.4, 26.7],
        "hth": [1, 2, 3, 6, 11, 15, 18, 20, 19, 13, 6, 2],
        "lsd": [38, 42, 50, 60, 68, 72, 75, 78, 74, 65, 52, 40],
        "angin": [5.5, 5.2, 4.5, 4.1, 4.8, 5.5, 6.2, 6.5, 6.0, 5.2, 4.6, 5.3],
        "tekanan": [1010.1, 1009.8, 1009.7, 1009.9, 1010.4, 1011.0, 1011.6, 1011.9, 1011.8, 1011.1, 1010.5, 1010.3],
        "etp": [100, 106, 122, 134, 145, 152, 156, 160, 155, 142, 120, 104],
        "radiasi": [390, 415, 470, 520, 560, 590, 600, 620, 595, 530, 450, 400],
        "uv": [5, 6, 8, 10, 10, 10, 10, 11, 10, 9, 7, 5]
    },
    "Balai Wilayah V - Jayapura (Maluku & Papua)": {
        "center": [-3.5, 132.0], "zoom": 5,
        "lat_range": np.arange(-4.5, -1.5, 0.5), "lon_range": np.arange(130.0, 137.0, 0.5),
        "ch": [220, 240, 260, 210, 190, 170, 160, 150, 140, 160, 180, 210],
        "suhu": [27.0, 27.1, 27.2, 27.3, 27.1, 26.8, 26.5, 26.6, 27.0, 27.4, 27.5, 27.2],
        "hth": [4, 5, 5, 4, 3, 3, 2, 3, 4, 5, 5, 4],
        "lsd": [55, 53, 50, 52, 48, 45, 42, 46, 50, 55, 58, 56],
        "angin": [3.8, 4.0, 3.9, 3.5, 3.8, 4.2, 4.5, 4.4, 4.1, 3.9, 3.6, 3.7],
        "tekanan": [1010.4, 1010.1, 1009.9, 1009.6, 1009.8, 1010.2, 1010.7, 1010.9, 1011.1, 1010.8, 1010.4, 1010.5],
        "etp": [125, 122, 118, 120, 114, 110, 105, 112, 120, 126, 130, 128],
        "radiasi": [490, 480, 460, 470, 450, 430, 410, 440, 470, 500, 520, 510],
        "uv": [8, 8, 8, 8, 7, 7, 6, 7, 8, 9, 9, 9]
    }
}

months = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']

# 5. ENGINE SIMULASI TIME-SERIES 31 TAHUN (1995 - 2026)
@st.cache_data
def generate_historical_31years(balai_name, param):
    np.random.seed(42) 
    years = list(range(1995, 2027))
    records = []
    
    for y in years:
        warming_effect = (y - 1995) * 0.02 if param == "Suhu Udara Rata-rata" else 0
        
        # Logika Anomali Klimatologi (El Nino / La Nina)
        climate_anomaly = 1.0
        if y in [1997, 2015, 2023]:
            if param == "Curah Hujan (CH)": climate_anomaly = 0.6
            elif param == "Hari Tanpa Hujan (HTH)": climate_anomaly = 1.4
            elif param in ["Lama Penyinaran Matahari", "Evapotranspirasi (ETP)", "Intensitas Radiasi Matahari"]: climate_anomaly = 1.2
        elif y in [1998, 2010, 2020, 2022]:
            if param == "Curah Hujan (CH)": climate_anomaly = 1.3
            elif param == "Hari Tanpa Hujan (HTH)": climate_anomaly = 0.5
            elif param in ["Lama Penyinaran Matahari", "Evapotranspirasi (ETP)", "Intensitas Radiasi Matahari"]: climate_anomaly = 0.8

        if balai_name == "SELURUH INDONESIA (Skala Nasional)":
            base_ch = [int(np.mean([balai_config[k]["ch"][i] for k in balai_config])) for i in range(12)]
            base_suhu = [round(np.mean([balai_config[k]["suhu"][i] for k in balai_config]), 1) for i in range(12)]
            base_hth = [int(np.mean([balai_config[k]["hth"][i] for k in balai_config])) for i in range(12)]
            base_lsd = [int(np.mean([balai_config[k]["lsd"][i] for k in balai_config])) for i in range(12)]
            base_angin = [round(np.mean([balai_config[k]["angin"][i] for k in balai_config]), 1) for i in range(12)]
            base_tekanan = [round(np.mean([balai_config[k]["tekanan"][i] for k in balai_config]), 1) for i in range(12)]
            base_etp = [int(np.mean([balai_config[k]["etp"][i] for k in balai_config])) for i in range(12)]
            base_radiasi = [int(np.mean([balai_config[k]["radiasi"][i] for k in balai_config])) for i in range(12)]
            base_uv = [int(np.mean([balai_config[k]["uv"][i] for k in balai_config])) for i in range(12)]
        else:
            base_ch = balai_config[balai_name]["ch"]
            base_suhu = balai_config[balai_name]["suhu"]
            base_hth = balai_config[balai_name]["hth"]
            base_lsd = balai_config[balai_name]["lsd"]
            base_angin = balai_config[balai_name]["angin"]
            base_tekanan = balai_config[balai_name]["tekanan"]
            base_etp = balai_config[balai_name]["etp"]
            base_radiasi = balai_config[balai_name]["radiasi"]
            base_uv = balai_config[balai_name]["uv"]
            
        for i, m in enumerate(months):
            if param == "Curah Hujan (CH)":
                val = int(base_ch[i] * climate_anomaly + np.random.randint(-20, 20))
                val = max(0, val)
                unit_str = "mm"
            elif param == "Suhu Udara Rata-rata":
                val = round(base_suhu[i] + warming_effect + np.random.uniform(-0.3, 0.3), 1)
                unit_str = "°C"
            elif param == "Kelembaban Udara": 
                val = int((85 - (base_suhu[i] * 0.4)) + np.random.randint(-3, 3))
                val = min(98, max(60, val))
                unit_str = "%"
            elif param == "Hari Tanpa Hujan (HTH)":
                val = int(base_hth[i] * climate_anomaly + np.random.randint(-1, 2))
                val = min(31, max(0, val))
                unit_str = "Hari"
            elif param == "Lama Penyinaran Matahari":
                val = int(base_lsd[i] * climate_anomaly + np.random.randint(-5, 5))
                val = min(100, max(10, val))
                unit_str = "%"
            elif param == "Kecepatan Angin":
                val = round(base_angin[i] + np.random.uniform(-0.5, 0.5), 1)
                unit_str = "Knots"
            elif param == "Tekanan Udara":
                val = round(base_tekanan[i] + np.random.uniform(-0.2, 0.2), 1)
                unit_str = "hPa"
            elif param == "Evapotranspirasi (ETP)":
                val = int(base_etp[i] * climate_anomaly + np.random.randint(-8, 8))
                unit_str = "mm"
            elif param == "Intensitas Radiasi Matahari":
                val = int(base_radiasi[i] * climate_anomaly + np.random.randint(-25, 25))
                unit_str = "W/m²"
            else: 
                val = int(base_uv[i] + np.random.randint(-1, 2))
                val = min(12, max(0, val))
                unit_str = "UV Index"
                
            records.append({"Tahun": y, "Bulan": m, "Nilai": val})
            
    return pd.DataFrame(records), unit_str

# Eksekusi database utama
df_historical, satuan = generate_historical_31years(pilihan_balai, parameter)

# --- FILTER BULAN BERJALAN OTOMATIS BERDASARKAN SYSTEM TIME (SINKRON WIB) ---
zona_wib = pytz.timezone('Asia/Jakarta')
waktu_sekarang = datetime.datetime.now(zona_wib)
tahun_sekarang = waktu_sekarang.year
bulan_sekarang_indeks = waktu_sekarang.month
bulan_tersedia_tahun_ini = months[:bulan_sekarang_indeks]

df_filtered_system = df_historical.copy()
if tahun_sekarang in df_filtered_system['Tahun'].values:
    df_filtered_system = df_filtered_system[
        (df_filtered_system['Tahun'] < tahun_sekarang) | 
        ((df_filtered_system['Tahun'] == tahun_sekarang) & (df_filtered_system['Bulan'].isin(bulan_tersedia_tahun_ini)))
    ]

# Mengambil nilai observasi peta berdasarkan slider sidebar
df_tahun_peta = df_filtered_system[df_filtered_system['Tahun'] == tahun_terpilih]
if bulan_terpilih in df_tahun_peta['Bulan'].values:
    nilai_bulan_ini = df_tahun_peta[df_tahun_peta['Bulan'] == bulan_terpilih]['Nilai'].values[0]
    status_observasi = True
else:
    nilai_bulan_ini = "Belum Ada Observasi"
    status_observasi = False

# 6. KARTU METRIK STATISTIK HISTORIS
st.subheader(f"📊 Tren Statistik: {parameter} — Periode Pengamatan 31 Tahun (1995 - 2026)")
col_m1, col_m2, col_m3 = st.columns(3)

nilai_normal_31th = round(df_filtered_system[df_filtered_system['Bulan'] == bulan_terpilih]['Nilai'].mean(), 1)

with col_m1:
    if status_observasi:
        st.markdown(f'<div class="metric-card"><h5>Kondisi Aktual Peta ({bulan_terpilih} {tahun_terpilih})</h5><h3>{nilai_bulan_ini} {satuan}</h3><p style="color:#1e88e5;">📍 Sesuai Pilihan Slider</p></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="metric-card"><h5>Kondisi Aktual Peta ({bulan_terpilih} {tahun_terpilih})</h5><h3>{nilai_bulan_ini}</h3><p style="color:#7f8c8d;">❌ Data Belum Dirilis</p></div>', unsafe_allow_html=True)
with col_m2:
    st.markdown(f'<div class="metric-card" style="border-left-color: #43a047;"><h5>Nilai Normal Iklim (31 Tahun)</h5><h3>{nilai_normal_31th} {satuan}</h3><p style="color:#43a047;">🏛️ Baseline 1995-2026 ({bulan_terpilih})</p></div>', unsafe_allow_html=True)
with col_m3:
    if status_observasi:
        anomali = round(nilai_bulan_ini - nilai_normal_31th, 1)
        warna_anomali = "#d32f2f" if anomali > 0 and parameter in ["Suhu Udara Rata-rata", "Kecepatan Angin", "Indeks Ultraviolet (UV)", "Hari Tanpa Hujan (HTH)"] else "#2e7d32"
        st.markdown(f'<div class="metric-card" style="border-left-color: {warna_anomali};"><h5>Anomali Parameter</h5><h3>{" " if anomali > 0 else ""}{anomali} {satuan}</h3><p style="color:{warna_anomali};">⚠️ Deviasi Historis</p></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="metric-card" style="border-left-color: #7f8c8d;"><h5>Anomali Parameter</h5><h3>-</h3><p style="color:#7f8c8d;">⚠️ Tidak Dapat Dihitung</p></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 7. LAYOUT UTAMA (Peta Spasial vs Panel Grafik Analisis)
kolom_kiri, kolom_kanan = st.columns([5, 2])

with kolom_kiri:
    st.subheader(f"🗺️ Peta Distribusi Spasial Tahun {tahun_terpilih}")
    
    if pilihan_balai == "SELURUH INDONESIA (Skala Nasional)":
        map_center, map_zoom = [-2.5, 118.0], 5
        list_balai_to_draw = list(balai_config.keys())
    else:
        map_center, map_zoom = balai_config[pilihan_balai]["center"], balai_config[pilihan_balai]["zoom"]
        list_balai_to_draw = [pilihan_balai]
        
    peta = folium.Map(location=map_center, zoom_start=map_zoom, tiles="CartoDB positron")
    
    if status_observasi:
        for nama_b in list_balai_to_draw:
            b_info = balai_config[nama_b]
            val_base = nilai_bulan_ini if pilihan_balai != "SELURUH INDONESIA (Skala Nasional)" else df_filtered_system[(df_filtered_system['Tahun'] == tahun_terpilih) & (df_filtered_system['Bulan'] == bulan_terpilih)]['Nilai'].mean()
            
            for lt in b_info["lat_range"]:
                for ln in b_info["lon_range"]:
                    val_spatial = val_base + np.sin(lt * 2) * (val_base * 0.005 if parameter == "Tekanan Udara" else 0.07)
                    val_spatial = round(max(0, val_spatial), 1)
                    
                    if parameter == "Curah Hujan (CH)":
                        color_grid = "#e0f3db" if val_spatial < 150 else ("#a8ddb5" if val_spatial < 300 else "#43a2ca")
                    elif parameter == "Suhu Udara Rata-rata":
                        color_grid = "#fee8c8" if val_spatial < 26.5 else ("#fdbb84" if val_spatial < 27.5 else "#e34a33")
                    elif parameter == "Kelembaban Udara":
                        color_grid = "#e0ecf4" if val_spatial < 80 else ("#9ebcda" if val_spatial < 85 else "#8856a7")
                    elif parameter == "Hari Tanpa Hujan (HTH)":
                        color_grid = "#31a354" if val_spatial <= 5 else ("#fec44f" if val_spatial <= 10 else ("#f03b20" if val_spatial <= 20 else "#67000d"))
                    elif parameter == "Lama Penyinaran Matahari":
                        color_grid = "#fff7bc" if val_spatial < 50 else ("#fec44f" if val_spatial < 75 else "#d95f0e")
                    elif parameter == "Kecepatan Angin":
                        color_grid = "#e0f5ff" if val_spatial < 5 else ("#74a9cf" if val_spatial < 8 else "#0570b0")
                    elif parameter == "Tekanan Udara":
                        color_grid = "#f7f7f7" if val_spatial < 1010 else ("#cccccc" if val_spatial < 1012 else "#525252")
                    elif parameter == "Evapotranspirasi (ETP)":
                        color_grid = "#e7e1ef" if val_spatial < 120 else ("#c994c7" if val_spatial < 150 else "#dd1c77")
                    elif parameter == "Intensitas Radiasi Matahari":
                        color_grid = "#ffeda0" if val_spatial < 450 else ("#feb24c" if val_spatial < 600 else "#f03b20")
                    else: 
                        color_grid = "#31a354" if val_spatial < 3 else ("#fec44f" if val_spatial < 6 else ("#df65b0" if val_spatial < 8 else "#980043"))

                    folium.Rectangle(
                        bounds=[[lt, ln], [lt + 0.4, ln + 0.4]],
                        fill=True,
                        color=color_grid,
                        fill_color=color_grid,
                        fill_opacity=0.4,
                        weight=1,
                        popup=f"<b>Grid {nama_b.split(' - ')[0]}</b><br>{parameter}: {val_spatial} {satuan}"
                    ).add_to(peta)
                    
            folium.Marker(location=b_info["center"], popup=f"<b>Kantor {nama_b.split(' - ')[0]}</b>").add_to(peta)
    
    st_folium(peta, width=950, height=520, key=f"peta_31th_{pilihan_balai}_{parameter}_{tahun_terpilih}")

with kolom_kanan:
    st.subheader("📈 Analisis Deret Waktu & Variabilitas")
    
    st.write(f"**Tren Perubahan Tahunan Rata-rata (1995 - 2026):**")
    df_yearly = df_filtered_system.groupby("Tahun")["Nilai"].mean().reset_index()
    st.line_chart(df_yearly.set_index("Tahun"), height=180)
    
    st.markdown("---")
    
    st.write("🔍 **Deteksi Spesifik Variabilitas Bulanan**")
    daftar_tahun_tersedia = sorted(list(df_filtered_system['Tahun'].unique()), reverse=True)
    tahun_analisis_spesifik = st.selectbox("Pilih Tahun yang Ingin Dibedah:", daftar_tahun_tersedia, index=0)
    
    df_tahun_spesifik = df_filtered_system[df_filtered_system['Tahun'] == tahun_analisis_spesifik].copy()
    df_tahun_spesifik['Bulan'] = pd.Categorical(df_tahun_spesifik['Bulan'], categories=months, ordered=True)
    df_tahun_spesifik = df_tahun_spesifik.sort_values('Bulan')
    
    if len(df_tahun_spesifik) > 0:
        st.write(f"**Variabilitas Bulanan {parameter} pada Tahun {tahun_analisis_spesifik}:**")
        st.line_chart(df_tahun_spesifik.set_index("Bulan")["Nilai"], height=180)
        
        st.write("**Tabel Dataset Terpilih:**")
        df_tabel_tampil = df_tahun_spesifik[['Bulan', 'Nilai']].reset_index(drop=True)
        df_tabel_tampil.columns = ['Bulan', f'Nilai ({satuan})']
        
        st.dataframe(df_tabel_tampil, height=180, use_container_width=True, key=f"tbl_view_{parameter.replace(' ', '_')}_{tahun_analisis_spesifik}")
        
        csv_data = df_tabel_tampil.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=f"📥 Unduh Data {parameter} Tahun {tahun_analisis_spesifik} (.csv)",
            data=csv_data,  
            file_name=f"Data_{parameter.replace(' ', '_')}_{pilihan_balai.split(' - ')[0]}_{tahun_analisis_spesifik}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"btn_dl_{parameter.replace(' ', '_')}_{tahun_analisis_spesifik}"  
        )
    else:
        st.info(f"Belum ada rekaman data observasi bulanan untuk tahun {tahun_analisis_spesifik}.")