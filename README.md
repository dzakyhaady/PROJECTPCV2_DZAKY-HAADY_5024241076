## Identitas, repository dan menu utama

Nama: Dzaky Haady. NRP: 5024241076.

Repository: https://github.com/dzakyhaady/PROJECTPCV2_DZAKY-HAADY_5024241076

Jalankan dari folder yang memuat main.py:

```powershell
py -m pip install -r requirements.txt
py main.py
```

Menu membantu merekam, mengekstrak gambar, mengkalibrasi, mengukur, dan mengevaluasi. Pengukuran masih berbantuan klik. Rekaman asli: **belum tersedia**. Hasil evaluasi nyata: **belum tersedia**. Lihat [pemeriksaan repository](docs/REVIEW_REPOSITORY.md) dan [panduan laboratorium](MULAI_DI_LAB.md).

Evaluasi: isi data/evaluation.csv dengan kolom label,manual_cm,program_cm, lalu jalankan py evaluate.py data/evaluation.csv. Hasil dibuat di results/evaluation.md.

# Proyek 2 — Pengukuran Subjek dan Objek dengan Stereo Camera

**Mata kuliah:** Pengolahan Citra dan Video  
**Status:** kerangka program tersedia; pengambilan data, pengujian dengan kamera laboratorium, dan hasil evaluasi belum diisi.

Program ini memproses **video stereo side-by-side (SBS)** dengan kamera kiri pada sisi kiri frame dan kamera kanan pada sisi kanan frame. Alur kerja: ekstraksi pasangan frame chessboard, kalibrasi stereo, rectification, disparity, rekonstruksi jarak, pengukuran 3D berbantuan klik, dan evaluasi terhadap ukuran manual. Pemrosesan memakai OpenCV dan NumPy; modul lain yang digunakan berasal dari pustaka standar Python.

## Struktur repository

```text
.
├── calibrate.py                 # Kalibrasi intrinsics dan stereo dari pasangan gambar
├── calibration_io.py            # Membaca kalibrasi NPZ atau OpenCV YAML
├── extract.py                   # Ekstrak pasangan frame dari video SBS
├── measure.py                   # Rectification, disparity, jarak, dan pengukuran manual
├── requirements.txt
├── data/
│   ├── calibration/{left,right}/ # Frame chessboard hasil ekstraksi
│   └── videos/                   # Video rekaman sendiri (tidak dilacak Git)
├── contoh/                       # YAML contoh, bukan data kalibrasi pribadi
├── outputs/                      # CSV dan bukti rectification (tidak dilacak Git)
└── laporan.md                    # Template laporan dan evaluasi
```

## Persiapan pengambilan data

Untuk daftar persiapan khusus sesi kamera lab dan langkah kalibrasi, lihat [KALIBRASI.md](KALIBRASI.md).

1. Gunakan stereo camera laboratorium dan rekam pasangan kiri/kanan yang tersinkron sebagai SBS. Pastikan kiri berada di bagian kiri frame. Jika perangkat menghasilkan dua file terpisah, sesuaikan program agar membaca keduanya tersinkron—jangan menggabungkan rekaman dengan waktu berbeda.
2. Cetak chessboard datar. Catat **jumlah sudut dalam** pada kolom dan baris serta ukur panjang sisi kotak dalam cm. Jangan menyamakan jumlah kotak dengan jumlah sudut dalam.
3. Rekam 20–30 posisi chessboard: variasikan jarak, kemiringan, posisi tengah/tepi. Pola harus terdeteksi di kedua kamera. Hindari mengubah fokus, zoom, resolusi, atau posisi relatif kamera setelah kalibrasi.
4. Rekam video subjek dari kepala hingga kaki sambil memegang objek. Pilih objek kaku dengan tekstur yang tampak di kedua kamera. Ukur tinggi subjek dan dimensi objek secara manual; catat metode serta titik ujung ukur.
5. Catat kamera, resolusi per kamera, FPS, baseline (jika diketahui), ukuran papan, dan ukuran manual untuk laporan.

## Instalasi dan penggunaan

Python diperlukan. Instal dependensi:

```powershell
python -m pip install -r requirements.txt
```

Ekstrak setiap 20 frame sebagai pasangan gambar kiri/kanan:

```powershell
python extract.py data/videos/chessboard_sbs.mp4 --every 20
```

Kalibrasikan dengan jumlah sudut dalam dan sisi kotak yang **diukur pada papan Anda**:

```powershell
python calibrate.py --cols 9 --rows 6 --square-cm 2.5
```

Perintah di atas hanya contoh. Ganti nilainya sesuai papan nyata. Hasil kalibrasi disimpan sebagai `calibration.npz`.

Jalankan pengukuran pada video SBS dengan resolusi per kamera yang sama dengan kalibrasi:

```powershell
python measure.py data/videos/subject_sbs.mp4
```

Tekan **spasi** untuk menjeda frame. Klik dua ujung ukuran pada tampilan kamera kiri. Program mengambil median depth dari patch kecil di sekitar klik, menghitung jarak 3D dalam cm, dan mencetak Z rata-rata. Ulangi untuk tinggi subjek serta panjang, lebar, dan tinggi objek yang terlihat. Tekan **ESC** untuk membatalkan pilihan titik atau keluar. CSV tercatat di `outputs/measurements.csv`; gambar rectification untuk frame terukur juga disimpan di `outputs/`.

Setiap baris CSV adalah satu pasangan titik/ukuran. Catat label ukuran (misalnya `tinggi_subjek` atau `panjang_objek`), hasil ukur manual, dan kondisi pengukuran pada `laporan.md`. Ukuran yang dihasilkan adalah jarak lurus 3D antara dua titik yang diklik, bukan deteksi otomatis atau estimasi kontur. Bagian tubuh/objek yang tertutup atau tidak terlihat tidak dapat diukur.

## Memeriksa rectification, disparity, dan jarak

Jendela **Rectification** menampilkan gambar kiri dan kanan dengan garis bantu horizontal. Periksa ciri yang sama pada kedua gambar dan laporkan selisih koordinat vertikalnya (\(|y_L-y_R|\)) untuk beberapa korespondensi. Garis bantu sendiri tidak membuktikan rectification benar. Jendela **Disparity** membantu melihat area dengan pencocokan stereo; area tanpa tekstur, oklusi, refleksi, atau tepi siluet bisa menghasilkan depth tidak valid atau keliru.

Program memakai StereoSGBM dan reproyeksi OpenCV (`Q`). Skala hasil bergantung pada satuan sisi kotak saat kalibrasi. Karena perintah kalibrasi meminta cm, jarak dan ukuran yang direkonstruksi dinyatakan dalam cm.

## Evaluasi

Bandingkan minimal tiga pengulangan per ukuran (dan, bila memungkinkan, pada beberapa jarak). Isi tabel di `laporan.md` dengan nilai manual, hasil program, galat absolut \(|ukur-program - ukur-manual|\), dan galat relatif \(100\times galat absolut / ukur-manual\). Laporkan rata-rata dan sebaran hasil, serta bahas faktor seperti kalibrasi, pencahayaan, tekstur, oklusi, sinkronisasi, dan ketepatan klik. Gunakan data eksperimen Anda sendiri; jangan mengisi hasil yang belum diukur.

## Kalibrasi YAML contoh

`contoh/stereo_calibration_abrar.yaml` dan `contoh/stereo_calibration_yuke.yaml` adalah contoh parameter dari konfigurasi kamera lain, bukan hasil kalibrasi proyek ini. Resolusi per kamera pada contoh adalah 640×480 sehingga video SBS yang cocok berukuran 1280×480. Satuan translasi tidak tercantum; gunakan hanya setelah mengonfirmasi satuan dan kecocokan perangkat, resolusi, serta konfigurasi fisiknya. Contoh penggunaan jika satuannya telah dipastikan cm:

```powershell
python measure.py data/videos/subject_sbs.mp4 --calibration contoh/stereo_calibration_yuke.yaml --yaml-unit cm
```

Untuk memenuhi tugas, lakukan dan dokumentasikan kalibrasi sendiri menggunakan chessboard. Jangan menggabungkan parameter dari dua file YAML.

## Isi laporan dan pengumpulan

Lengkapi `laporan.md`, tambahkan video rekaman sendiri atau tautan yang dapat diakses, gambar bukti rectification/disparity, keluaran pengukuran, serta evaluasi. Video besar dikecualikan dari Git melalui `.gitignore`; unggah ke penyimpanan yang dapat diakses dan cantumkan tautannya di laporan, atau gunakan Git LFS bila tersedia dan diizinkan. Pastikan izin orang yang terekam.

**Deadline yang tercantum pada instruksi tugas:** 13 Desember 2026, pukul 23.59 WIB. Remote lokal menunjuk ke repository GitHub di bawah; status publikasi terbaru belum diverifikasi.

## Mulai cepat di laboratorium
Buka [MULAI_DI_LAB.md](MULAI_DI_LAB.md) untuk urutan perekaman, kalibrasi dan pemeriksaan sebelum mengembalikan kamera. `record_stereo.py` merekam perangkat SBS tunggal ke AVI; tekan R mulai dan Q selesai. Format keluaran kamera harus diperiksa terlebih dahulu.


Untuk dua perangkat kamera terpisah, pilih menu 7 di `py main.py`. Ikuti [langkah pertama di lab](PERTAMA_DI_LAB.md). Script `capture_dual.py` menyimpan pasangan chessboard dan video SBS. Sinkronisasi exposure memerlukan dukungan perangkat; pembukaan dua kamera bersamaan saja belum menjaminnya.
