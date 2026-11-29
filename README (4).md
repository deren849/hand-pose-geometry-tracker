# Hand Tracker

🇮🇩 Bahasa Indonesia | 🇬🇧 [English](README.en.md)

Pelacak tangan lewat webcam dengan Python. Program ini mengenali pose jari lalu menggambar bentuk geometris, serta memperkirakan jarak.

## Fitur
- Melacak sampai 2 tangan (21 titik per tangan)
- Mengenali pose: love, lingkaran, segitiga, dan kotak
- Perkiraan jarak ujung jempol ke ujung telunjuk
- Perkiraan jarak tangan ke kamera (setelah kalibrasi)
- 4 gaya tampilan

## Kebutuhan
- Laptop/PC dengan webcam
- **Python 3.9 – 3.14** (64-bit) dan pip 20.3 atau lebih baru
- **Windows:** 64-bit (x86_64 atau ARM64)
- **Mac:** Apple Silicon (M1 atau lebih baru). Mac Intel tidak tercantum sebagai platform yang didukung MediaPipe
- Internet untuk memasang library dan mengunduh model pertama kali

## Isi folder
| File | Keterangan |
|---|---|
| `hand_tracker.py` | program utama |
| `requirements.txt` | daftar library |
| `README.md` / `README.en.md` | panduan |

File `hand_landmarker.task` (model) akan diunduh otomatis saat program pertama kali dijalankan.

Ekstrak file ZIP terlebih dahulu sebelum mengikuti langkah di bawah.

---

## Instalasi di Windows

**1. Pasang Python.** Unduh dari [python.org/downloads](https://www.python.org/downloads/). Kalau installer menampilkan pilihan **Add python.exe to PATH**, centang pilihan itu.

**2. Buka terminal di folder proyek.** Buka folder `hand-tracker` (yang berisi `hand_tracker.py`), klik kolom alamat di File Explorer, ketik `cmd`, lalu tekan Enter.

**3. Cek versi Python.**
```bat
python --version
```
Kalau perintah `python` tidak dikenali, coba ganti dengan `py`.

**4. Buat dan aktifkan virtual environment.**
```bat
python -m venv .venv
.venv\Scripts\activate.bat
```
Kalau memakai **PowerShell**, perintah aktivasinya `.venv\Scripts\Activate.ps1`. Kalau ditolak, gunakan Command Prompt (cmd).

**5. Pasang library.**
```bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**6. Jalankan.**
```bat
python hand_tracker.py
```

**Menjalankan lagi lain waktu:**
```bat
.venv\Scripts\activate.bat
python hand_tracker.py
```

---

## Instalasi di Mac

**1. Pasang Python.** Unduh dari [python.org/downloads](https://www.python.org/downloads/).

**2. Buka Terminal di folder proyek.** Buka aplikasi **Terminal**, ketik `cd ` (dengan spasi), seret folder `hand-tracker` ke jendela Terminal, lalu tekan Enter.

**3. Cek versi Python.**
```bash
python3 --version
```

**4. Buat dan aktifkan virtual environment.**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**5. Pasang library.**
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**6. Jalankan.**
```bash
python hand_tracker.py
```
Kalau Mac meminta izin kamera, pilih **Izinkan/Allow**. Kalau kamera tetap tidak terbuka, buka **System Settings → Privacy & Security → Camera**, aktifkan izin untuk Terminal (atau VS Code), lalu tutup dan buka lagi aplikasinya.

**Menjalankan lagi lain waktu:**
```bash
source .venv/bin/activate
python hand_tracker.py
```

---

## Cara pakai

Klik jendela kamera dulu agar tombol berfungsi.

| Tombol | Fungsi |
|---|---|
| `b` | ganti gaya: penuh → hanya garis → neon → geometri saja |
| `n` | tampilkan/sembunyikan nomor titik (tidak terlihat di gaya "hanya garis" dan "geometri saja") |
| `k` | kalibrasi jarak ke kamera |
| `q` | keluar |

### Pose dua tangan
| Bentuk | Cara membuat pose |
|---|---|
| ❤️ Love | ujung kedua telunjuk bertemu di atas dan melengkung ke bawah, kedua jempol bertemu di bawah |
| ⭕ Lingkaran | kedua telunjuk melengkung seperti kubah, ujung telunjuk bertemu, ujung jempol bertemu |
| 🔺 Segitiga | ujung kedua telunjuk bertemu di atas, kedua jempol tetap terpisah |
| ⬛ Kotak | kedua tangan membentuk huruf L seperti bingkai foto, tanpa menyilang |

### Pose satu tangan
| Bentuk | Cara membuat pose |
|---|---|
| ⭕ Lingkaran | pose "OK": ujung jempol dan telunjuk bertemu membentuk lubang, jari tengah terbuka |
| 🔺 Segitiga (cara 1) | jempol, telunjuk, dan jari tengah terbuka; jari manis dan kelingking dilipat |
| 🔺 Segitiga (cara 2) | jempol dan telunjuk membentuk sudut lancip; tiga jari lain dilipat |

Kalau pose dua tangan terbaca, pose satu tangan tidak diperiksa. Love hanya tersedia sebagai pose dua tangan.

### Kalibrasi jarak
1. Tunjukkan **satu** tangan, telapak menghadap lurus ke kamera.
2. Ukur jarak tangan ke kamera **50 cm**.
3. Tekan `k`.

Angka jarak (cm) hanyalah **perkiraan**, bukan pengganti alat ukur. Kalibrasi hilang saat program ditutup.

## Tips agar pose mudah terbaca
- Gunakan cahaya yang cukup, terutama dari depan.
- Usahakan seluruh tangan terlihat di layar.
- Tahan pose sebentar dan hindari gerakan terlalu cepat.
- Saat jari saling menutupi, deteksi bisa meleset. Coba ubah sedikit sudut tangan.

## Kalau bermasalah
| Masalah | Solusi |
|---|---|
| `No module named 'cv2'` atau `'mediapipe'` | aktifkan `.venv`, lalu ulangi langkah 5. Di VS Code, pilih interpreter dari `.venv` |
| `No matching distribution found for mediapipe` | cek versi Python (3.9–3.14, 64-bit) dan jenis perangkat di bagian Kebutuhan |
| `kamera tidak bisa di buka` | tutup aplikasi lain yang memakai kamera, cek izin kamera, atau ubah `NOMOR_KAMERA = 0` menjadi `1` |
| Gagal mengunduh model | unduh [hand_landmarker.task](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) lewat browser, lalu taruh di folder yang sama dengan `hand_tracker.py` |
| Mac: `CERTIFICATE_VERIFY_FAILED` | buka folder Python di **Applications**, lalu jalankan **Install Certificates.command** |
| Folder dipindahkan atau disalin dari laptop lain, lalu error | hapus folder `.venv` dan buat ulang. `.venv` tidak untuk dibagikan |
