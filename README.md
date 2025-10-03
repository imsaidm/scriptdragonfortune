# BTC Analytics Backend

Backend untuk analisis data BTC, termasuk metrik seperti MVRV, Z-Score, dan analisis netflow. Aplikasi ini dibangun menggunakan **Flask** dan **SQLAlchemy** dengan struktur modular untuk kemudahan pengembangan dan pemeliharaan.

---

## 📋 Table of Contents
- [Features](#features)
- [Setup and Installation](#setup-and-installation)
- [Project Structure](#project-structure)
- [How to Run](#how-to-run)
- [Endpoints](#endpoints)
- [Testing](#testing)

---

## ✨ Features
- **MVRV Calculation**: Menghitung Market Value to Realized Value (MVRV) untuk BTC.
- **Z-Score Calculation**: Mengukur deviasi harga BTC dari rata-rata historis.
- **Netflow Analysis**: Analisis aliran BTC dan stablecoin di bursa.
- **Holder Analysis**: Analisis distribusi dan tren holder BTC.
- **Optimized Queries**: Menggunakan SQLAlchemy untuk query yang efisien.
- **Error Handling**: Penanganan error yang terpusat.
- **Modular Structure**: Mudah dikembangkan dengan struktur direktori yang jelas.

---

## 🛠️ Setup and Installation

### 1. Clone Repository
```bash
git clone git remote add origin https://github.com/imsaidm/scriptdragonfortune.git
cd scriptdragonfortune
```

### 2. Install Dependencies
Gunakan Python versi 3.9 atau lebih baru.

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables
Buat file `.env` di root direktori dan isi dengan konfigurasi berikut:

```env
FLASK_ENV=development
SECRET_KEY=your-secret-key
DB_USER=test_db
DB_PASS=test_db
DB_HOST=localhost
DB_PORT=3306
DB_NAME=test_db
```

### 4. Setup Database
Pastikan database MySQL sudah berjalan, dan buat database sesuai dengan nama di `.env` (`test_db`).

### 5. Run the Application
Untuk menjalankan aplikasi dalam mode development:
```bash
python main.py
```

Aplikasi akan berjalan di `http://127.0.0.1:5000`.

---

## 📂 Project Structure

Berikut adalah struktur direktori dan penjelasan fungsi masing-masing:

```
backend/
├── app/
│   ├── __init__.py          # Inisialisasi aplikasi Flask
│   ├── config.py            # Konfigurasi aplikasi (database, environment, dll.)
│   ├── models/              # Definisi model database
│   │   ├── etf_flow.py      # Model untuk ETF flow (tidak digunakan)
│   │   ├── lsr.py           # Model untuk Long-Short Ratio (LSR)
│   │   ├── market.py        # Model untuk data pasar (candlestick)
│   │   ├── netflow.py       # Model untuk analisis netflow
│   │   ├── oi.py            # Model untuk Open Interest (OI)
│   │   ├── price.py         # Model untuk data harga (tidak digunakan)
│   │   ├── trade.py         # Model untuk data perdagangan
│   ├── routes/              # Definisi endpoint API
│   │   ├── __init__.py      # Inisialisasi blueprint
│   │   ├── holder.py        # Endpoint untuk analisis holder
│   │   ├── netflow.py       # Endpoint untuk analisis netflow
│   │   ├── valuation.py     # Endpoint untuk MVRV dan Z-Score
│   ├── services/            # Logika bisnis dan pengolahan data
│   │   ├── __init__.py      # Inisialisasi service
│   │   ├── holder_service.py # Service untuk analisis holder
│   │   ├── netflow_service.py # Service untuk analisis netflow
│   │   ├── valuation_service.py # Service untuk MVRV dan Z-Score
│   ├── utils/               # Utility functions
│   │   ├── db.py            # Inisialisasi database dan query helper
│   │   ├── helpers.py       # Helper untuk data processing dan response formatting
├── main.py                  # Entry point aplikasi
├── requirements.txt         # Daftar dependencies Python
```

### Penjelasan Direktori:
1. **`app/models/`**: Berisi definisi model database menggunakan SQLAlchemy.
   - `netflow.py`: Model untuk analisis aliran BTC di bursa.
   - `oi.py`: Model untuk data Open Interest (OI).
   - `market.py`: Model untuk data candlestick pasar.
   - `trade.py`: Model untuk data perdagangan.
   - Model lainnya seperti `etf_flow.py` dan `price.py` saat ini tidak digunakan.
   
2. **`app/routes/`**: Berisi endpoint API untuk berbagai fitur seperti valuation, netflow, dan holder analysis.
   - `valuation.py`: Endpoint untuk menghitung MVRV dan Z-Score.
   - `netflow.py`: Endpoint untuk analisis aliran BTC dan stablecoin.
   - `holder.py`: Endpoint untuk analisis distribusi dan tren holder BTC.

3. **`app/services/`**: Berisi logika bisnis untuk setiap fitur. Service ini memproses data dari database dan mengembalikan hasil ke endpoint.
   - `valuation_service.py`: Logika untuk menghitung MVRV dan Z-Score.
   - `netflow_service.py`: Logika untuk analisis aliran BTC dan stablecoin.
   - `holder_service.py`: Logika untuk analisis distribusi dan tren holder BTC.

4. **`app/utils/`**: Berisi fungsi utilitas seperti koneksi database, helper untuk data processing, dan response formatting.
   - `db.py`: Inisialisasi database dan helper untuk query.
   - `helpers.py`: Helper untuk memproses data, validasi input, dan format response.

5. **`main.py`**: Entry point untuk menjalankan aplikasi.

---

## 🚀 How to Run

### Development Mode
Untuk menjalankan aplikasi dalam mode development:
```bash
python main.py
```

Aplikasi akan berjalan di `http://127.0.0.1:5000`.

---

## 📡 Endpoints

Berikut adalah daftar endpoint yang tersedia:

### 1. **Valuation**
- **GET `/api/v1/valuation/btc/valuation`**
  - Menghitung MVRV dan Z-Score untuk BTC.
  - Query params:
    - `days` (opsional, default: 30): Periode untuk Z-Score.

### 2. **Holder Analysis**
- **GET `/api/v1/holder/btc/holder-distribution`**
  - Mendapatkan distribusi holder BTC.
  - Query params:
    - `timeframe` (opsional, default: 24h): Rentang waktu analisis.
- **GET `/api/v1/holder/btc/holder-trends`**
  - Mendapatkan tren holder BTC.
  - Query params:
    - `type` (opsional, default: global): Jenis analisis (global/top).
    - `days` (opsional, default: 7): Periode analisis.

### 3. **Netflow Analysis**
- **GET `/api/v1/netflow/exchange/netflow`**
  - Mendapatkan analisis netflow BTC dan stablecoin.
  - Query params:
    - `days` (opsional, default: 7): Periode analisis.
- **GET `/api/v1/netflow/exchange/netflow-trends`**
  - Mendapatkan tren netflow BTC atau stablecoin.
  - Query params:
    - `symbol` (opsional, default: BTC): Simbol koin (BTC, USDT, dll.).
    - `days` (opsional, default: 30): Periode analisis.

### 4. **Health Check**
- **GET `/health`**
  - Mengecek status aplikasi.

---

## 🛡️ Error Handling

Semua endpoint memiliki penanganan error terpusat:
- **404**: Resource not found.
- **500**: Internal server error.
- **Custom Errors**: Pesan error spesifik untuk setiap kasus.