# Proyek 2 - Pengukuran Subjek dan Objek dengan Stereo Camera

Nama: Dzaky Haady. NRP: 5024241076. Mata kuliah: Pengolahan Citra dan Video.

Repository: https://github.com/dzakyhaady/PROJECTPCV2_DZAKY-HAADY_5024241076

Status: kode persiapan tersedia. Kalibrasi sendiri, video asli, bukti rectification dan evaluasi nyata belum dilengkapi. Deadline pada instruksi awal: 13 Desember 2026, 23.59 WIB.

## Cara menjalankan
Buka terminal di folder yang memuat main.py. Jalankan:

```powershell
py -m pip install -r requirements.txt
py main.py
```

Anda hanya perlu membuka main.py melalui perintah tersebut. Skrip di src dan tools dipanggil otomatis oleh menu.

| Menu | Tindakan |
|---|---|
| 1 | Buka dua perangkat kamera; S menyimpan pasangan chessboard, Q selesai |
| 2 | Kalibrasi dari folder sesi menu 1; masukkan sudut dalam dan sisi kotak nyata |
| 3 | Rekam subjek ke folder sesi baru; R mulai, Q selesai |
| 4 | Rectification, disparity, jarak, dan pengukuran pada video |
| 5 | Evaluasi pasangan ukuran manual dan hasil program |
| 6 | Alat tambahan untuk satu perangkat SBS atau ekstraksi video |

Urutan utama: menu 1, 2, 3, 4, 5. Folder sesi awal yang disarankan adalah data/sessions/papan01 dan data/sessions/subjek01. Jika sudah ada, gunakan nama baru dan sesuaikan masukan menu berikutnya.

## Struktur
| Lokasi | Isi |
|---|---|
| main.py | Menu yang digunakan pengguna |
| src/ | Mesin kalibrasi, pembaca kalibrasi, perekam dua kamera, pengukuran, evaluasi |
| tools/ | Perekam satu perangkat SBS dan ekstraksi frame; opsional |
| docs/ | Panduan detail; mulai dari [panduan terbaru](docs/PANDUAN_UTAMA.md) |
| data/ | Rekaman, pasangan gambar, CSV evaluasi |
| outputs/ | CSV dan gambar keluaran pengukuran |
| results/ | Hasil terpilih untuk laporan/pengumpulan |
| laporan.md | Template laporan yang perlu dilengkapi |

## Cara kerja dan batasan
Program menggunakan OpenCV dan NumPy serta pustaka standar Python. Kalibrasi tiap kamera dilanjutkan kalibrasi stereo dan rectification. StereoSGBM menghasilkan disparity; matriks Q mengubahnya menjadi koordinat 3D. Kalibrasi dengan ukuran kotak dalam cm menghasilkan koordinat dalam cm.

Dua kamera dibaca berpasangan dengan grab/retrieve. Ini tidak menjamin sinkronisasi exposure; gunakan dukungan sinkronisasi lab dan tahan pose. Kamera kiri/kanan, resolusi, fokus, dan posisi relatif harus tetap antara kalibrasi dan pengukuran. Jika perangkat menghasilkan satu SBS, gunakan menu 6 dan panduan jalur tambahan.

Pengukuran masih berbantuan klik dua ujung 3D, bukan segmentasi otomatis. SPASI menjeda video, lalu klik dua titik; ESC membatalkan atau keluar. Catat label ukuran dan frame. Depth di batas siluet/permukaan polos dapat salah. Ukuran tersembunyi tidak dapat diukur. Periksa bahwa metode ini sesuai penilaian dosen.

Garis horizontal rectification hanya panduan. Laporkan selisih y beberapa titik yang sama antara pandangan kiri/kanan. Bandingkan tinggi tubuh, dimensi objek yang terlihat, serta kedalaman dengan ukuran manual yang memiliki acuan konsisten.

## Evaluasi dan pengumpulan
Isi data/evaluation.csv dengan kolom label,manual_cm,program_cm, satu baris per pengulangan dan desimal titik. Menu 5 menghasilkan results/evaluation.md. Targetkan tiga pengulangan per dimensi; bahas setiap dimensi/jarak secara terpisah. Galat absolut = |program - manual|; galat persen = 100 x galat absolut / manual.

Lengkapi laporan.md dan ringkasan hasil di README. Video asli: belum tersedia. Video hasil: belum tersedia. Kalibrasi dan hasil nyata: belum tersedia. Data besar serta outputs diabaikan Git. Salin bukti yang dipilih dan kalibrasi pribadi ke results; cantumkan tautan video yang dapat diakses. YAML teman hanya referensi dan tidak menggantikan kalibrasi sendiri.
