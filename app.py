
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import os

# =========================================
# 1. KONFIGURASI WEBSITE
# =========================================

st.set_page_config(
    page_title="CABAI INSIGHT",
    page_icon="🌶️",
    layout="wide"
)

st.title("🌶️ CABAI INSIGHT")

st.markdown("""
**Sistem Informasi Harga dan Peluang Pasar Cabai Merah
di Provinsi Sumatera Utara**

Mendukung keputusan penjualan dan pembelian.
""")

st.divider()


# =========================================
# 2. KONEKSI DATABASE NEON
# =========================================

def get_database_url():

    database_url = os.getenv("DATAWAREHOUSE_URL")

    if database_url:
        return database_url

    try:
        return st.secrets["datawarehouse"]["url"]

    except Exception:
        st.error("Koneksi database belum dikonfigurasi.")
        st.stop()


def read_data(query):

    conn = None

    try:
        conn = psycopg2.connect(
            get_database_url(),
            connect_timeout=20,
            sslmode="require"
        )

        df = pd.read_sql_query(query, conn)

        return df

    finally:
        if conn is not None:
            conn.close()


# =========================================
# 3. MENGAMBIL DATA DARI DATA WAREHOUSE
# =========================================

try:
    df = read_data("""
        SELECT *
        FROM dw.vw_cabai_tren
        ORDER BY tanggal
    """)

    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["harga"] = pd.to_numeric(df["harga"])

except Exception as e:
    st.error(f"Gagal mengambil data: {e}")
    st.stop()


# =========================================
# 4. FILTER KABUPATEN/KOTA
# =========================================

daftar_kota = sorted(df["kabupaten"].dropna().unique())

pilihan_kota = st.multiselect(
    "Pilih Kabupaten/Kota",
    daftar_kota,
    default=daftar_kota
)

data = df[df["kabupaten"].isin(pilihan_kota)]

if data.empty:
    st.warning("Silakan pilih minimal satu kabupaten/kota.")
    st.stop()


# =========================================
# 5. INFORMASI UTAMA
# =========================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Data Harga",
    len(data)
)

col2.metric(
    "Jumlah Kabupaten/Kota",
    data["kabupaten"].nunique()
)

col3.metric(
    "Rata-rata Harga Cabai",
    f"Rp{data['harga'].mean():,.0f}/kg"
)

st.divider()


# =========================================
# 6. GRAFIK PERKEMBANGAN HARGA
# =========================================

st.subheader("Perkembangan Harga Cabai Merah")

fig = px.line(
    data,
    x="tanggal",
    y="harga",
    color="kabupaten",
    markers=True,
    labels={
        "tanggal": "Tanggal",
        "harga": "Harga (Rp/Kg)",
        "kabupaten": "Kabupaten/Kota"
    }
)

st.plotly_chart(fig, use_container_width=True)


# =========================================
# 7. PERBANDINGAN HARGA TERBARU
# =========================================

st.subheader("Perbandingan Harga Terbaru")

terbaru = (
    data.sort_values("tanggal")
    .groupby("kabupaten")
    .tail(1)
    [["kabupaten", "tanggal", "harga"]]
    .sort_values("harga", ascending=False)
)

st.dataframe(
    terbaru,
    use_container_width=True,
    hide_index=True
)


# =========================================
# 8. TABEL SELURUH DATA
# =========================================

st.subheader("Data Harga Cabai Merah")

st.dataframe(
    data.sort_values(["kabupaten", "tanggal"]),
    use_container_width=True,
    hide_index=True
)
