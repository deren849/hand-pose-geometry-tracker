# Hand Pose & Geometry Tracker

Aplikasi pelacakan tangan (hand tracking) secara real-time berbasis Python, OpenCV, dan MediaPipe Tasks API. Program ini mampu mengukur jarak antar jari, mengestimasi jarak tangan ke kamera, serta mendeteksi dan merender bentuk geometri interaktif dari pose 1 tangan maupun 2 tangan.

## Fitur Utama

* **Deteksi Landmark Real-Time:** Melacak hingga 2 tangan secara bersamaan dengan penghalusan gerakan (smoothing) agar visual tetap stabil.
* **Pengenalan Pose Geometri:**
  * **1 Tangan:** Lingkaran (pose 'O') dan Segitiga (mode V telunjuk-tengah atau sudut lancip jempol-telunjuk).
  * **2 Tangan:** Love (hati), Lingkaran besar, Segitiga, dan Kotak/Bingkai.
* **4 Mode Visualisasi:** Beralih antara tampilan `penuh`, `hanya garis`, `neon`, dan `geometri saja`[cite: 1].
* **Estimasi Jarak:** Mengukur jarak ujung jempol dan telunjuk (dalam piksel dan sentimeter) serta estimasi jarak telapak tangan ke kamera setelah kalibrasi[cite: 1].
* **Unduh Model Otomatis:** Otomatis mengunduh file model `hand_landmarker.task` dari Google Storage saat pertama kali dijalankan jika file belum tersedia[cite: 1].

## Prasyarat & Instalasi

1. Pastikan Python 3.8 atau versi lebih baru sudah terpasang.
2. Clone repository ini:
   ```bash
   git clone [https://github.com/deren849/hand-pose-geometry-tracker.git](https://github.com/deren849/hand-pose-geometry-tracker.git)
   cd hand-pose-geometry-tracker
