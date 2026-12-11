# Klasic Game SOS

Tugas UAS

Nama :
1. Hazwan Fahmi Ghailan
2. Gusti Muhammad Akmal
3. Ihsan Fadhilah

game ini adalah game sos klasik dimana kita yang akan di main kan oleh kita sebagai player melawan komputer
game ini web based yang artinya kalian tidak perlu melakukan clone dan cukup download main asset jika ingin di jalankan secara lokal

## Cara Setup & Menjalankan (Django Web)

1. Buat virtual environment (sekali saja saat pertama kali setup):
   ```powershell
   python -m venv venv
   ```
2. Aktifkan virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   *(Jika memakai CMD: `venv\Scripts\activate.bat`. Jika PowerShell memblokir script, jalankan dulu: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`)*
3. Install seluruh dependency dari `requirements.txt`:
   ```powershell
   pip install -r requirements.txt
   ```
4. Jalankan migrasi database lokal:
   ```powershell
   python manage.py migrate
   ```
5. Jalankan server Django:
   ```powershell
   python manage.py runserver
   ```
   Lalu buka `http://127.0.0.1:8000/` (landing page) atau `http://127.0.0.1:8000/game/` (halaman game).
