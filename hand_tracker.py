import math
import os
import time
import urllib.request

import cv2
import mediapipe as mp
import numpy as np

FOLDER = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(FOLDER, "hand_landmarker.task")
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)
NOMOR_KAMERA = 0
JARAK_KALIBRASI_CM = 50

SAMBUNGAN = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # jempol
    (0, 5), (5, 6), (6, 7), (7, 8),          # telunjuk
    (5, 9), (9, 10), (10, 11), (11, 12),     # jari tengah
    (9, 13), (13, 14), (14, 15), (15, 16),   # jari manis
    (13, 17), (17, 18), (18, 19), (19, 20),  # kelingking
    (0, 17),
]

HALUS = 0.35
MODE_TAMPILAN = ["penuh", "hanya garis", "neon", "geometri saja"]


def unduh_model():
    if os.path.exists(MODEL_PATH):
        return
    print("mengunduh model, tunggu ya")
    sementara = MODEL_PATH + ".part"
    urllib.request.urlretrieve(MODEL_URL, sementara)
    os.replace(sementara, MODEL_PATH)
    print("model tersimpan di", MODEL_PATH)


def jarak_2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def jarak_3d(a, b):
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def jarak_norm(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def jari_menekuk(dunia, ujung, sendi, toleransi=1.02):
    return jarak_3d(dunia[0], dunia[ujung]) < jarak_3d(dunia[0], dunia[sendi]) * toleransi


def sudut_2d(a, b, c):
    """Menghitung sudut ABC dalam derajat (0 - 180)."""
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0 or n2 == 0:
        return 0.0
    cos_t = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cos_t))


def hitung_lingkaran_pas(daftar_titik):
    """Menghitung pusat dan radius lingkaran yang pas di dalam lubang jari."""
    pts = np.array(daftar_titik, dtype=np.float64)
    pusat = pts.mean(axis=0)
    jarak_ke_pusat = np.linalg.norm(pts - pusat, axis=1)
    radius = float(np.mean(jarak_ke_pusat))
    return pusat[0], pusat[1], max(radius, 12.0)


# 1. LOGIKA POSE 1 TANGAN (LINGKARAN & SEGITIGA)

def deteksi_lingkaran_o(dunia, titik):
    """Pose 'O' 1 tangan: ujung 4 & 8 bertemu membentuk lingkaran berongga."""
    telapak_3d = jarak_3d(dunia[0], dunia[9])
    telapak_2d = jarak_2d(titik[0], titik[9])
    if telapak_3d == 0 or telapak_2d == 0:
        return False

    ujung_bertemu = jarak_3d(dunia[4], dunia[8]) / telapak_3d < 0.42
    lebar_rongga = jarak_2d(titik[3], titik[6]) / telapak_2d > 0.22
    tinggi_rongga = jarak_2d(titik[2], titik[7]) / telapak_2d > 0.25
    tengah_terbuka = not jari_menekuk(dunia, 12, 10, toleransi=0.98)
    return ujung_bertemu and lebar_rongga and tinggi_rongga and tengah_terbuka


def deteksi_segitiga_satu_tangan(dunia, titik):
    """Segitiga 1 Tangan:
    Mode A: Telunjuk (8) & Jari Tengah (12) membentuk V bersama Jempol (4)
    Mode B: Jempol & Telunjuk membentuk sudut lancip (25°-75°) dengan 3 jari lain menekuk.
    """
    telapak_3d = jarak_3d(dunia[0], dunia[9])
    if telapak_3d == 0:
        return False

    tiga_terbuka = (
        not jari_menekuk(dunia, 8, 6, toleransi=1.0)
        and not jari_menekuk(dunia, 12, 10, toleransi=1.0)
        and jari_menekuk(dunia, 16, 14, toleransi=1.05)
        and jari_menekuk(dunia, 20, 18, toleransi=1.05)
        and (jarak_3d(dunia[8], dunia[12]) / telapak_3d > 0.30)
        and (jarak_3d(dunia[4], dunia[8]) / telapak_3d > 0.45)
    )
    if tiga_terbuka:
        return True

    sudut_lancip = sudut_2d(titik[4], titik[2], titik[8])
    tiga_jari_tekuk = (
        jari_menekuk(dunia, 12, 10, toleransi=1.05)
        and jari_menekuk(dunia, 16, 14, toleransi=1.05)
        and jari_menekuk(dunia, 20, 18, toleransi=1.05)
    )
    return (
        (jarak_3d(dunia[4], dunia[8]) / telapak_3d > 0.40)
        and (25.0 <= sudut_lancip <= 75.0)
        and tiga_jari_tekuk
    )


# 2. LOGIKA POSE 2 TANGAN

def deteksi_love_dua_tangan(tangan1, titik1, tangan2, titik2):
    """Love 2 Tangan: Telunjuk bertemu di atas DAN menekuk ke bawah, jempol bertemu di bawah."""
    telapak = (jarak_norm(tangan1[0], tangan1[9]) + jarak_norm(tangan2[0], tangan2[9])) / 2
    if telapak == 0:
        return False

    telunjuk_bertemu = jarak_norm(tangan1[8], tangan2[8]) / telapak < 0.38
    jempol_bertemu = jarak_norm(tangan1[4], tangan2[4]) / telapak < 0.42
    tinggi_cukup = jarak_norm(tangan1[8], tangan1[4]) / telapak > 0.45

    lekukan_atas_t1 = titik1[8][1] > titik1[7][1] and titik1[7][1] >= titik1[6][1] - 5
    lekukan_atas_t2 = titik2[8][1] > titik2[7][1] and titik2[7][1] >= titik2[6][1] - 5
    return telunjuk_bertemu and jempol_bertemu and tinggi_cukup and (lekukan_atas_t1 or lekukan_atas_t2)


def deteksi_lingkaran_dua_tangan(tangan1, titik1, tangan2, titik2):
    """Lingkaran 2 Tangan: Kedua telunjuk membentuk kubah melengkung ke atas, kedua jempol membentuk lengkungan bawah."""
    telapak = (jarak_norm(tangan1[0], tangan1[9]) + jarak_norm(tangan2[0], tangan2[9])) / 2
    if telapak == 0:
        return False

    telunjuk_bertemu = jarak_norm(tangan1[8], tangan2[8]) / telapak < 0.42
    jempol_bertemu = jarak_norm(tangan1[4], tangan2[4]) / telapak < 0.45
    tinggi_cukup = jarak_norm(tangan1[8], tangan1[4]) / telapak > 0.50

    kubah_atas = (titik1[8][1] <= titik1[7][1] + 8) and (titik2[8][1] <= titik2[7][1] + 8)
    lebar_lingkaran = jarak_2d(titik1[6], titik2[6]) > jarak_2d(titik1[8], titik1[4]) * 0.65
    return telunjuk_bertemu and jempol_bertemu and tinggi_cukup and kubah_atas and lebar_lingkaran


def deteksi_segitiga_dua_tangan(tangan1, tangan2):
    """Segitiga 2 Tangan: Ujung telunjuk bertemu di puncak atas, jempol & pangkal di bawah terpisah lebar."""
    telapak = (jarak_norm(tangan1[0], tangan1[9]) + jarak_norm(tangan2[0], tangan2[9])) / 2
    if telapak == 0:
        return False

    telunjuk_bertemu = jarak_norm(tangan1[8], tangan2[8]) / telapak < 0.38
    jempol_terpisah = jarak_norm(tangan1[4], tangan2[4]) / telapak > 0.45
    pangkal_terpisah = jarak_norm(tangan1[2], tangan2[2]) / telapak > 0.50
    tinggi_segitiga = jarak_norm(tangan1[8], tangan1[4]) / telapak > 0.45
    return telunjuk_bertemu and jempol_terpisah and pangkal_terpisah and tinggi_segitiga


def deteksi_kotak_dua_tangan(tangan1, dunia1, titik1, tangan2, dunia2, titik2):
    """Kotak / Bingkai 2 Tangan: Tangan kiri di kiri, tangan kanan di kanan (tidak menyilang)."""
    telapak = (jarak_norm(tangan1[0], tangan1[9]) + jarak_norm(tangan2[0], tangan2[9])) / 2
    if telapak == 0:
        return False

    kiri, kanan = (titik1, titik2) if titik1[0][0] < titik2[0][0] else (titik2, titik1)
    tidak_menyilang = (kiri[8][0] < kanan[8][0]) and (kiri[4][0] < kanan[4][0])
    if not tidak_menyilang:
        return False

    t1_siku = (
        jarak_3d(dunia1[4], dunia1[8]) / max(jarak_3d(dunia1[0], dunia1[9]), 1e-5) > 0.60
        and not jari_menekuk(dunia1, 8, 6, toleransi=1.02)
    )
    t2_siku = (
        jarak_3d(dunia2[4], dunia2[8]) / max(jarak_3d(dunia2[0], dunia2[9]), 1e-5) > 0.60
        and not jari_menekuk(dunia2, 8, 6, toleransi=1.02)
    )
    telunjuk_terpisah = jarak_norm(tangan1[8], tangan2[8]) / telapak > 0.55
    jempol_terpisah = jarak_norm(tangan1[4], tangan2[4]) / telapak > 0.55
    return t1_siku and t2_siku and telunjuk_terpisah and jempol_terpisah


# 3. FUNGSI RENDER & HELPER

def tulis(gambar, teks, posisi, warna=(255, 255, 255), skala=0.6):
    font = cv2.FONT_HERSHEY_SIMPLEX
    (w, h), dasar = cv2.getTextSize(teks, font, skala, 1)
    x, y = posisi
    cv2.rectangle(gambar, (x - 3, y - h - 3), (x + w + 3, y + dasar + 3), (0, 0, 0), -1)
    cv2.putText(gambar, teks, posisi, font, skala, warna, 1, cv2.LINE_AA)


def gambar_kerangka(gambar, titik, tampil_nomor, mode):
    if mode == "geometri saja":
        return
    ketebalan = 1 if mode == "hanya garis" else 2
    warna_garis = (140, 140, 140) if mode == "hanya garis" else (200, 200, 200)
    for a, b in SAMBUNGAN:
        cv2.line(gambar, titik[a], titik[b], warna_garis, ketebalan, cv2.LINE_AA)
    if mode != "hanya garis":
        for i, p in enumerate(titik):
            cv2.circle(gambar, p, 4, (0, 200, 255), -1, cv2.LINE_AA)
            if tampil_nomor:
                tulis(gambar, str(i), (p[0] + 5, p[1] - 5), skala=0.4)


def buat_titik_love(pusat_x, pusat_y, ukuran, sudut_miring=0.0):
    t = np.linspace(0, 2 * np.pi, 60)
    x = 16 * (np.sin(t) ** 3)
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    skala = ukuran / 16.0
    x *= skala
    y *= skala
    cos_s = math.cos(sudut_miring)
    sin_s = math.sin(sudut_miring)
    xr = x * cos_s - y * sin_s + pusat_x
    yr = x * sin_s + y * cos_s + pusat_y
    return np.column_stack((xr, yr)).astype(np.int32)


def render_geometri(gambar, mode, warna, poligon=None, lingkaran=None):
    if poligon is not None:
        if mode in ("penuh", "geometri saja"):
            lapisan = gambar.copy()
            cv2.fillPoly(lapisan, [poligon], warna)
            cv2.addWeighted(lapisan, 0.3, gambar, 0.7, 0, dst=gambar)
            cv2.polylines(gambar, [poligon], True, warna, 3, cv2.LINE_AA)
        elif mode == "hanya garis":
            cv2.polylines(gambar, [poligon], True, warna, 2, cv2.LINE_AA)
        elif mode == "neon":
            cv2.polylines(gambar, [poligon], True, warna, 8, cv2.LINE_AA)
            cv2.polylines(gambar, [poligon], True, (255, 255, 255), 2, cv2.LINE_AA)
    elif lingkaran is not None:
        pusat, radius = lingkaran
        if mode in ("penuh", "geometri saja"):
            lapisan = gambar.copy()
            cv2.circle(lapisan, pusat, radius, warna, -1, cv2.LINE_AA)
            cv2.addWeighted(lapisan, 0.3, gambar, 0.7, 0, dst=gambar)
            cv2.circle(gambar, pusat, radius, warna, 3, cv2.LINE_AA)
        elif mode == "hanya garis":
            cv2.circle(gambar, pusat, radius, warna, 2, cv2.LINE_AA)
        elif mode == "neon":
            cv2.circle(gambar, pusat, radius, warna, 8, cv2.LINE_AA)
            cv2.circle(gambar, pusat, radius, (255, 255, 255), 2, cv2.LINE_AA)


def haluskan_nilai(memori, kunci, nilai_baru):
    arr = np.array(nilai_baru, dtype=np.float64)
    if kunci in memori and memori[kunci].shape == arr.shape:
        arr = memori[kunci] + HALUS * (arr - memori[kunci])
    memori[kunci] = arr
    return arr


def gambar_pose_geometri(gambar, daftar_tangan, memori, terlihat, mode):
    pose_aktif = []
    sudah_dipakai_2tangan = False

    # 1. Evaluasi Pose 2 Tangan
    if len(daftar_tangan) == 2:
        t1, t2 = daftar_tangan[0], daftar_tangan[1]
        titik1, dunia1, tangan1 = t1["titik"], t1["dunia"], t1["tangan"]
        titik2, dunia2, tangan2 = t2["titik"], t2["dunia"], t2["tangan"]

        atas = ((titik1[8][0] + titik2[8][0]) / 2, (titik1[8][1] + titik2[8][1]) / 2)
        bawah = ((titik1[4][0] + titik2[4][0]) / 2, (titik1[4][1] + titik2[4][1]) / 2)

        if deteksi_love_dua_tangan(tangan1, titik1, tangan2, titik2):
            kunci = "love_2tangan"
            terlihat.add(kunci)
            cx = (atas[0] + bawah[0]) / 2
            cy = (atas[1] + bawah[1]) / 2
            ukuran = max(jarak_2d(atas, bawah) * 0.55, 22)
            sudut = math.atan2(bawah[0] - atas[0], bawah[1] - atas[1]) * -1

            cx, cy, ukuran, sudut = haluskan_nilai(memori, kunci, [cx, cy, ukuran, sudut])
            kurva_love = buat_titik_love(cx, cy, ukuran, sudut)
            render_geometri(gambar, mode, (147, 20, 255), poligon=kurva_love)
            tulis(gambar, "Pose: Love (2 Tangan)", (int(cx) - 75, int(cy)), (147, 20, 255))
            pose_aktif.append("Love (2 Tangan)")
            sudah_dipakai_2tangan = True

        elif deteksi_lingkaran_dua_tangan(tangan1, titik1, tangan2, titik2):
            kunci = "lingkaran_2tangan"
            terlihat.add(kunci)
            cx, cy, radius = hitung_lingkaran_pas([
                titik1[8], titik2[8],
                titik1[6], titik2[6],
                titik1[3], titik2[3],
                titik1[4], titik2[4],
            ])
            cx, cy, radius = haluskan_nilai(memori, kunci, [cx, cy, radius])
            render_geometri(gambar, mode, (255, 0, 255), lingkaran=((int(cx), int(cy)), int(radius)))
            tulis(gambar, "Pose: Lingkaran (2 Tangan)", (int(cx) - 90, int(cy) - int(radius) - 10), (255, 0, 255))
            pose_aktif.append("Lingkaran (2 Tangan)")
            sudah_dipakai_2tangan = True

        elif deteksi_segitiga_dua_tangan(tangan1, tangan2):
            kunci = "segitiga_2tangan"
            terlihat.add(kunci)
            data_sudut = [
                atas[0], atas[1],
                titik1[4][0], titik1[4][1],
                titik2[4][0], titik2[4][1],
            ]
            halus = haluskan_nilai(memori, kunci, data_sudut)
            poligon = halus.reshape(3, 2).astype(np.int32)
            render_geometri(gambar, mode, (255, 200, 0), poligon=poligon)
            tulis(gambar, "Pose: Segitiga (2 Tangan)", (int(atas[0]) - 85, int(atas[1]) - 15), (255, 200, 0))
            pose_aktif.append("Segitiga (2 Tangan)")
            sudah_dipakai_2tangan = True

        elif deteksi_kotak_dua_tangan(tangan1, dunia1, titik1, tangan2, dunia2, titik2):
            kunci = "kotak_2tangan"
            terlihat.add(kunci)
            kiri, kanan = (t1, t2) if t1["titik"][0][0] < t2["titik"][0][0] else (t2, t1)
            tk, tn = kiri["titik"], kanan["titik"]
            data_sudut = [
                tk[8][0], tk[8][1],
                tn[8][0], tn[8][1],
                tn[4][0], tn[4][1],
                tk[4][0], tk[4][1],
            ]
            halus = haluskan_nilai(memori, kunci, data_sudut)
            poligon = halus.reshape(4, 2).astype(np.int32)
            render_geometri(gambar, mode, (0, 255, 120), poligon=poligon)
            tulis(gambar, "Pose: Kotak (2 Tangan)", (int(atas[0]) - 80, int(atas[1]) - 15), (0, 255, 120))
            pose_aktif.append("Kotak (2 Tangan)")
            sudah_dipakai_2tangan = True

    # 2. Evaluasi Pose 1 Tangan (hanya Lingkaran & Segitiga)
    if not sudah_dipakai_2tangan:
        for t in daftar_tangan:
            titik, dunia, label = t["titik"], t["dunia"], t["label"]

            if deteksi_lingkaran_o(dunia, titik):
                kunci = f"lingkaran_{label}"
                terlihat.add(kunci)
                cx, cy, radius = hitung_lingkaran_pas([
                    titik[4], titik[3], titik[2],
                    titik[5], titik[6], titik[7], titik[8],
                ])
                cx, cy, radius = haluskan_nilai(memori, kunci, [cx, cy, radius])
                render_geometri(gambar, mode, (255, 0, 255), lingkaran=((int(cx), int(cy)), int(radius)))
                tulis(gambar, "Pose: Lingkaran", (int(cx) - 55, int(cy) - int(radius) - 10), (255, 0, 255))
                pose_aktif.append("Lingkaran")

            elif deteksi_segitiga_satu_tangan(dunia, titik):
                kunci = f"segitiga_1tangan_{label}"
                terlihat.add(kunci)
                if not jari_menekuk(dunia, 12, 10, toleransi=1.0):
                    data_sudut = [
                        titik[4][0], titik[4][1],
                        titik[8][0], titik[8][1],
                        titik[12][0], titik[12][1],
                    ]
                else:
                    pangkal_x = (titik[2][0] + titik[5][0]) / 2
                    pangkal_y = (titik[2][1] + titik[5][1]) / 2
                    data_sudut = [
                        titik[4][0], titik[4][1],
                        titik[8][0], titik[8][1],
                        pangkal_x, pangkal_y,
                    ]
                halus = haluskan_nilai(memori, kunci, data_sudut)
                poligon = halus.reshape(3, 2).astype(np.int32)
                render_geometri(gambar, mode, (0, 255, 255), poligon=poligon)
                tulis(gambar, "Pose: Segitiga", (titik[8][0] - 45, titik[8][1] - 15), (0, 255, 255))
                pose_aktif.append("Segitiga")

    return ", ".join(pose_aktif) if pose_aktif else "tidak ada"


def main():
    unduh_model()

    opsi = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=2,
    )

    kamera = cv2.VideoCapture(NOMOR_KAMERA)
    if not kamera.isOpened():
        print("kamera tidak bisa di buka")
        return

    tampil_nomor = True
    indeks_mode = 0
    konstanta_jarak = None
    mulai = time.monotonic()
    waktu_terakhir = -1
    memori = {}

    with mp.tasks.vision.HandLandmarker.create_from_options(opsi) as pendeteksi:
        while True:
            berhasil, frame = kamera.read()
            if not berhasil:
                print("kamera gagal")
                break

            frame = cv2.flip(frame, 1)
            tinggi, lebar = frame.shape[:2]

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            gambar_mp = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            waktu_ms = max(int((time.monotonic() - mulai) * 1000), waktu_terakhir + 1)
            waktu_terakhir = waktu_ms
            hasil = pendeteksi.detect_for_video(gambar_mp, waktu_ms)

            terlihat = set()
            mode_aktif = MODE_TAMPILAN[indeks_mode]

            daftar_tangan = []
            daftar_jarak = []
            for n, (tangan, dunia) in enumerate(
                zip(hasil.hand_landmarks, hasil.hand_world_landmarks)
            ):
                titik = [(int(t.x * lebar), int(t.y * tinggi)) for t in tangan]
                label_dasar = hasil.handedness[n][0].category_name if n < len(hasil.handedness) else "Hand"
                label = f"{label_dasar}_{n}"
                ukuran_tangan = (
                    max(jarak_2d(titik[5], titik[17]), 1.0),
                    max(jarak_2d(titik[0], titik[9]), 1.0),
                )
                daftar_tangan.append({
                    "tangan": tangan,
                    "titik": titik,
                    "dunia": dunia,
                    "label": label,
                    "ukuran": ukuran_tangan,
                })

                gambar_kerangka(frame, titik, tampil_nomor, mode_aktif)

                if mode_aktif != "geometri saja":
                    piksel = jarak_2d(titik[4], titik[8])
                    cm = jarak_3d(dunia[4], dunia[8]) * 100
                    cv2.line(frame, titik[4], titik[8], (0, 255, 0), 2, cv2.LINE_AA)
                    tengah = (
                        (titik[4][0] + titik[8][0]) // 2,
                        (titik[4][1] + titik[8][1]) // 2,
                    )
                    tulis(frame, f"{piksel:.0f}px ~{cm:.1f}cm", tengah, (0, 255, 0))

                if konstanta_jarak is not None:
                    ke_kamera = abs(min(k / u for k, u in zip(konstanta_jarak, ukuran_tangan)))
                    daftar_jarak.append(f"{label_dasar}: ~{ke_kamera:.0f}cm")
                    tulis(
                        frame,
                        f"Jarak: ~{ke_kamera:.0f} cm",
                        (titik[0][0] - 45, titik[0][1] + 25),
                        (255, 255, 0),
                        skala=0.5,
                    )

            pose_terdeteksi = gambar_pose_geometri(frame, daftar_tangan, memori, terlihat, mode_aktif)
            for k in list(memori):
                if k not in terlihat:
                    del memori[k]

            tulis(frame, f"Mode (b): {mode_aktif} | Geometri: {pose_terdeteksi}", (10, 25))
            if konstanta_jarak is None:
                tulis(frame, f"Tekan k pada jarak {JARAK_KALIBRASI_CM} cm", (10, 50))
            elif daftar_jarak:
                tulis(frame, f"Jarak kamera: {' | '.join(daftar_jarak)}", (10, 50))
            tulis(
                frame,
                "n: nomor | b: mode | k: kalibrasi | q: keluar",
                (10, tinggi - 15),
                skala=0.5,
            )

            cv2.imshow("hand tracker", frame)

            tombol = cv2.waitKey(1) & 0xFF
            if ord("A") <= tombol <= ord("Z"):
                tombol += 32
            if tombol == ord("q"):
                break
            elif tombol == ord("n"):
                tampil_nomor = not tampil_nomor
            elif tombol == ord("b"):
                indeks_mode = (indeks_mode + 1) % len(MODE_TAMPILAN)
            elif tombol == ord("k") and daftar_tangan:
                konstanta_jarak = [u * JARAK_KALIBRASI_CM for u in daftar_tangan[0]["ukuran"]]
                print("kalibrasi tersimpan")

    kamera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()