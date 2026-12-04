# Career Reality Check: Dashboard Streamlit

Prototype inovasi BI untuk DICTIO Career Intelligence. Isi dan angka sama dengan
dashboard Excel (`dashboard_career_reality_check.xlsx`). **Seluruh data sintetis (fiktif).**

## Isi folder

| File | Fungsi |
|---|---|
| `app.py` | Aplikasi dashboard |
| `requirements.txt` | Daftar library Python |
| `.streamlit/config.toml` | Tema terang (agar tulisan tetap terbaca walau perangkat memakai mode gelap) |
| `data/*.csv` | Data dari warehouse Career Reality Check (8 file) |

## A. Menjalankan di laptop (Mac)

1. Buka **Terminal**.
2. Pastikan Python 3 terpasang: `python3 --version`
   (jika belum ada, install dari https://www.python.org/downloads/).
3. Masuk ke folder aplikasi. Cara mudah: ketik `cd ` (dengan spasi), lalu seret folder
   `streamlit_app` dari Finder ke jendela Terminal, tekan Enter.
4. Install library (sekali saja): `python3 -m pip install -r requirements.txt`
5. Jalankan: `python3 -m streamlit run app.py`
6. Browser akan terbuka di `http://localhost:8501`. Untuk berhenti, tekan `Ctrl + C` di Terminal.

Tips demo: buka langsung mahasiswa tertentu dengan menambahkan `?sid=` di alamat, misalnya
`http://localhost:8501/?sid=STU01053`.

## B. Meng-online-kan (Streamlit Community Cloud, gratis)

1. Buat akun di https://github.com, lalu buat repository baru (misalnya `career-reality-check`).
2. Upload seluruh isi folder `streamlit_app` (app.py, requirements.txt, folder data) ke repository itu.
3. Buka https://share.streamlit.io, login dengan akun GitHub, klik **Create app**.
4. Pilih repository tadi, branch `main`, main file `app.py`, lalu **Deploy**.
5. Setelah beberapa menit, aplikasi punya link publik yang bisa dibuka dosen.

Catatan: data bersifat sintetis sehingga aman dipublikasikan.

## Halaman

1. **Dashboard mahasiswa**: Posisiku, Pasar untuk goal-ku, Prioritasku (Smart Priority), Bandingkan jalur
2. **Ringkasan pasar**: minat mahasiswa vs lowongan untuk 16 jalur
3. **Panduan**: cara pakai dan definisi 11 KPI

Contoh mahasiswa untuk demo: STU00082, STU01053, STU00451.
