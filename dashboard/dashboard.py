import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="Bike Sharing Dashboard (2011–2012)",
    page_icon="🚲",
    layout="wide",
)
sns.set_theme(style="whitegrid")

SEASON_MAP = {1: "Spring", 2: "Summer", 3: "Fall", 4: "Winter"}
YEAR_MAP = {0: 2011, 1: 2012}
WEATHER_MAP = {
    1: "Cerah / Berawan",
    2: "Berkabut / Mendung",
    3: "Hujan / Salju Ringan",
    4: "Cuaca Ekstrem",
}


@st.cache_data
def load_data():
    csv_path = os.path.join(os.path.dirname(__file__), "day.csv")
    df = pd.read_csv(csv_path)
    df["dteday"] = pd.to_datetime(df["dteday"])
    df["season_label"] = df["season"].map(SEASON_MAP)
    df["year_label"] = df["yr"].map(YEAR_MAP)
    df["weather_label"] = df["weathersit"].map(WEATHER_MAP)
    df["demand_tier"] = pd.qcut(
        df["cnt"],
        q=4,
        labels=["Low (Q1)", "Medium (Q2)", "High (Q3)", "Peak (Q4)"],
    )
    return df


day_df = load_data()

# Sidebar filter
st.sidebar.title("Filter Data")
min_date, max_date = day_df["dteday"].min().date(), day_df["dteday"].max().date()
date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered_df = day_df[(day_df["dteday"] >= start_dt) & (day_df["dteday"] <= end_dt)]
else:
    filtered_df = day_df.copy()

st.title("🚲 Bike Sharing Analytics Dashboard")
st.caption("Analisis Penyewaan Sepeda Harian Berdasarkan Kondisi Cuaca & Musim (2011–2012)")

# Ringkasan KPI utama
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Penyewaan (cnt)", f"{filtered_df['cnt'].sum():,}")
col2.metric("Rata-Rata Harian", f"{filtered_df['cnt'].mean():,.1f}")
col3.metric("Total Registered", f"{filtered_df['registered'].sum():,}")
col4.metric("Total Casual", f"{filtered_df['casual'].sum():,}")

st.divider()

# Pertanyaan 1: Pengaruh Kondisi Cuaca (2011-2012)
st.subheader("Pertanyaan 1: Penurunan Penyewaan Akibat Cuaca Hujan / Salju Ringan (2011–2012)")
q1_src = day_df
q1_df = (
    q1_src.groupby(["weathersit", "weather_label"], as_index=False)
    .agg(jumlah_hari=("cnt", "count"), rata_rata_cnt=("cnt", "mean"))
    .sort_values("weathersit")
)

mean_cerah = q1_df.loc[q1_df["weathersit"] == 1, "rata_rata_cnt"].values[0]
mean_hujan = q1_df.loc[q1_df["weathersit"] == 3, "rata_rata_cnt"].values[0]
turun_pct = ((mean_cerah - mean_hujan) / mean_cerah) * 100
selisih_cuaca = mean_cerah - mean_hujan

c1, c2 = st.columns([2, 1])
with c1:
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(
        q1_df["weather_label"],
        q1_df["rata_rata_cnt"],
        color=["#2b8cbe", "#74a9cf", "#d95f02"],
        width=0.55,
    )
    for bar, (_, row) in zip(bars, q1_df.iterrows()):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 100,
            f"{h:,.1f}\n({int(row['jumlah_hari'])} hari)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_ylabel("Rata-Rata Penyewaan Harian (cnt)")
    ax.set_ylim(0, max(q1_df["rata_rata_cnt"]) * 1.2)
    plt.tight_layout()
    st.pyplot(fig)

with c2:
    st.metric("Turun vs Cerah/Berawan", f"-{turun_pct:.2f}%", f"-{selisih_cuaca:,.2f} sepeda/hari")
    st.write(
        "Kondisi **Hujan / Salju Ringan** menurunkan rata-rata penyewaan harian dari "
        f"**{mean_cerah:,.2f}** menjadi **{mean_hujan:,.2f} sepeda/hari**."
    )

st.divider()

# Pertanyaan 2: Perbandingan Musim di Tahun 2012
st.subheader("Pertanyaan 2: Rata-Rata Penyewaan Harian per Musim (Tahun 2012)")
season_order = ["Fall", "Summer", "Winter", "Spring"]
q2_df = (
    day_df[day_df["year_label"] == 2012]
    .groupby(["season", "season_label"], as_index=False)
    .agg(jumlah_hari=("cnt", "count"), rata_rata_cnt=("cnt", "mean"))
)
q2_df["season_label"] = pd.Categorical(q2_df["season_label"], categories=season_order, ordered=True)
q2_df = q2_df.sort_values("season_label")

top_val = q2_df.loc[q2_df["season_label"] == "Fall", "rata_rata_cnt"].values[0]
low_val = q2_df.loc[q2_df["season_label"] == "Spring", "rata_rata_cnt"].values[0]
selisih_musim = top_val - low_val

m1, m2 = st.columns([2, 1])
with m1:
    fig2, ax2 = plt.subplots(figsize=(8.5, 4.8))
    bars2 = ax2.bar(
        q2_df["season_label"].astype(str),
        q2_df["rata_rata_cnt"],
        color=["#1b9e77", "#66a61e", "#7570b3", "#e7298a"],
        width=0.55,
    )
    for bar, (_, row) in zip(bars2, q2_df.iterrows()):
        h = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + 120,
            f"{h:,.1f}\n({int(row['jumlah_hari'])} hari)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    ax2.set_ylabel("Rata-Rata Penyewaan Harian (cnt)")
    ax2.set_ylim(0, max(q2_df["rata_rata_cnt"]) * 1.2)
    plt.tight_layout()
    st.pyplot(fig2)

with m2:
    st.metric("Selisih Fall vs Spring (2012)", f"+{selisih_musim:,.2f} sepeda/hari")
    st.write(
        f"Musim tertinggi di 2012 adalah **Fall** (**{top_val:,.2f} sepeda/hari**) dan terendah "
        f"adalah **Spring** (**{low_val:,.2f} sepeda/hari**)."
    )

st.divider()

# Analisis Lanjutan & Kesimpulan
st.subheader("Analisis Lanjutan: Musim × Cuaca (2011–2012)")
pivot_sw = day_df.pivot_table(
    index="season_label",
    columns="weather_label",
    values="cnt",
    aggfunc="mean",
).reindex(
    index=["Spring", "Summer", "Fall", "Winter"],
    columns=["Cerah / Berawan", "Berkabut / Mendung", "Hujan / Salju Ringan"],
)
fig3, ax3 = plt.subplots(figsize=(8, 4.2))
sns.heatmap(pivot_sw, annot=True, fmt=".1f", cmap="YlGnBu", linewidths=0.5, ax=ax3)
plt.tight_layout()
st.pyplot(fig3)

with st.expander("Lihat Conclusion & Rekomendasi Action Item"):
    st.markdown(
        "- **Pertanyaan 1:** Cuaca **Hujan / Salju Ringan** menurunkan rata-rata penyewaan harian **63,02%** (**-3.073,50 sepeda/hari**) dibanding **Cerah / Berawan** sepanjang 2011–2012.\n"
        "- **Pertanyaan 2:** Di tahun **2012**, **Fall** tertinggi (**6.824,24 sepeda/hari**) dan **Spring** terendah (**3.531,30 sepeda/hari**), dengan selisih **3.292,95 sepeda/hari**.\n"
        "- **Action Item:** Jadwalkan perawatan armada & redistribusi unit saat cuaca hujan/salju ringan, serta maksimalkan kesiapan armada pada musim *Fall* dan program retensi/promosi menjelang musim *Spring*."
    )