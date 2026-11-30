# Bike Sharing Data Analysis & Streamlit Dashboard

Proyek analisis data eksploratif (EDA) dan visualisasi penyewaan sepeda harian berdasarkan kondisi cuaca (2011–2012) serta musim (2012) menggunakan dataset `day.csv` (`Bike Sharing Dataset`).

## Ringkasan Temuan Utama
- **Pertanyaan 1 (Kondisi Cuaca, 2011–2012):** Rata-rata penyewaan harian (`cnt`) turun **63,02%** (**-3.073,50 sepeda/hari**) pada kondisi **Hujan / Salju Ringan** (**1.803,29 sepeda/hari**) dibandingkan **Cerah / Berawan** (**4.876,79 sepeda/hari**).
- **Pertanyaan 2 (Musim di Tahun 2012):** Musim dengan rata-rata penyewaan harian tertinggi adalah **Fall** (**6.824,24 sepeda/hari**) dan terendah adalah **Spring** (**3.531,30 sepeda/hari**), dengan selisih **3.292,95 sepeda/hari**.

## Persiapan & Setup Environment
1. Setup Environment - Anaconda
   ```bash
   python -m venv .venv
   .venv\Scripts\activate.bat
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run dashboard/dashboard.py
   ```
