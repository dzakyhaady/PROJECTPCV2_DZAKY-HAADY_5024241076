# Pengukuran Subjek dan Objek Menggunakan Stereo Camera

**Proyek 2 — Pengolahan Citra dan Video**  
**Nama:** Dzaky Haady  
**NRP:** 5024241076  

Program mengolah video dari dua kamera menjadi estimasi kedalaman, tinggi badan, serta lebar dan tinggi objek yang dipegang dalam sentimeter. Kalibrasi dilakukan sendiri menggunakan chessboard. Pemrosesan menggunakan **OpenCV dan NumPy**, dibantu modul standar Python.

**Status:** kalibrasi dan pengukuran dataset terbaru sudah dilakukan. Pengukuran manual tetap tersedia; tracking tubuh dan kotak otomatis tersedia melalui `src/contour_height.py` dengan segmentasi manusia OpenCV DNN dan pengukuran stereo, lihat [panduan tracking](TRACKING_TINGGI.md). Acuan tinggi badan terbaru dikoreksi pengguna menjadi **179 cm**; tabel lama yang memakai 178 cm perlu dibaca sebagai hasil historis. Tautan data dan video tersedia di bawah; laporan telah diisi berdasarkan data yang tersedia, dengan keterbatasan eksperimen dinyatakan terbuka. Hasil dalam README adalah hasil eksperimen yang tercatat, bukan jaminan akurasi pada semua kondisi.

## 1. Tujuan dan data eksperimen

| Data | Nilai/keterangan |
|---|---|
| Kamera | Stereo camera milik laboratorium; merek/model tidak dicatat |
| Resolusi per kamera | 640 × 480 piksel |
| Format video olahan | SBS: pandangan pertama di kiri, pandangan kedua di kanan |
| Dataset kalibrasi terbaru | `data/sessions/papan01_12`: 30 pasangan |
| Pola kalibrasi | 9 × 6 sudut dalam |
| Panjang sisi kotak | 2,4 cm sesuai pengukuran manual |
| Video pengukuran terbaru | `data/sessions/subjek01_2/stereo.avi` |
| Tinggi badan manual | 179 cm (koreksi terakhir pengguna) |
| Tinggi objek manual | 23,6 cm |
| Lebar objek manual | 17 cm |
| Jarak yang dilaporkan pengguna | Sekitar 260–280 cm; bukan catatan pembanding untuk setiap frame |

## Data foto dan video

| Materi | Tautan |
|---|---|
| Foto/frame kalibrasi | [Folder foto kalibrasi](https://drive.google.com/drive/folders/15ftZgv83ReGmCQotztRA3U5NVk6AAOwe?usp=sharing) |
| Video sumber stereo AVI | [stereo.avi](https://drive.google.com/file/d/1UPlhYCIRjeRCQE7iW1TsZmICqrMeuzbx/view?usp=sharing) |
| Video sumber versi MP4 | [stereo.mp4](https://drive.google.com/file/d/1TjZcQOnr4VIy3AJL39pv1lXRh0OkcxTW/view?usp=sharing) |
| Video demonstrasi hasil tracking | [tracking.mp4](https://drive.google.com/file/d/1mHFBkh8fndh2IvWJboIsgKx2pNF7y7ky/view?usp=sharing) |
| Laporan eksperimen | [laporan.md](laporan.md) |
| Pemeriksaan kelengkapan tugas | [AUDIT_KELENGKAPAN.md](AUDIT_KELENGKAPAN.md) |

AVI di Drive cocok dengan video lokal `subjek01_2/stereo.avi` berdasarkan MD5 `ca6d841f71c708aa1a83369a4c35e7b4`: rekaman subjek memegang objek, bukan video chessboard. MP4 dicantumkan sebagai versi yang diberikan pengguna; kesamaan frame/versinya dengan AVI belum dibandingkan. Foto chessboard disediakan pada folder terpisah. Metadata keempat tautan berhasil dibaca, tetapi izin akses tanpa login belum terverifikasi; pastikan dosen dapat membukanya.

## 2. Metode

1. Ambil pasangan chessboard dari berbagai jarak, lokasi dan kemiringan.
2. Deteksi sudut dalam, lalu jalankan kalibrasi tiap kamera dan kalibrasi stereo.
3. Gunakan hasil kalibrasi untuk rectification sehingga titik yang sama berada pada baris yang hampir sama.
4. Hitung disparity menggunakan StereoSGBM dan ubah menjadi koordinat 3D melalui matriks Q.
5. Mode manual memakai drag ROI dan median depth pusat. Mode otomatis memakai segmentasi manusia melalui OpenCV DNN, titik 3D kepala/kaki, serta deteksi warna/bentuk objek di sekitar tangan. Kedua mode dievaluasi terpisah.
6. Bandingkan hasil dengan pengukuran manual dan laporkan semua pengulangan yang dianalisis.

Untuk stereo horizontal yang sudah direktifikasi, kedalaman berkaitan dengan disparity melalui Z = f × B / d, dengan tanda mengikuti urutan kamera dan matriks kalibrasi. Implementasi menggunakan Q agar konsisten dengan kalibrasi. Program mendukung disparity positif atau negatif sesuai arah baseline.

Ukuran kotak dihitung dengan:

$$W = \frac{w_{px} Z_{median}}{f_x}, \qquad H = \frac{h_{px} Z_{median}}{f_y}$$

Bagian tengah ROI adalah area setelah margin 20% di setiap tepi. Perhitungan ini **mengasumsikan kedalaman permukaan hampir sama dan permukaan menghadap kamera**. Rumus ini berlaku untuk mode ROI dan bidang muka objek. Mode otomatis mengukur tubuh dengan jarak Euclidean titik 3D kepala dan kaki; lihat [rincian metode](TRACKING_TINGGI.md). Dimensi yang tertutup tidak dihasilkan.

## 3. Bukti pengambilan dan pengolahan

### Chessboard dan indikator deteksi

![Deteksi sudut dan petak bagian dalam chessboard pada dua kamera](docs/images/chessboard_tracking.png)

Gambar menunjukkan contoh pasangan dari dataset baru. Titik sudut dan grid membantu memeriksa apakah pola terbaca. Status deteksi bukan jaminan akurasi kalibrasi. Seluruh papan harus terlihat, rata, dan tidak blur.

### Video stereo sebelum rectification

![Frame 533 dari video stereo asli](docs/images/stereo_asli.png)

### Sesudah rectification

![Frame 533 setelah rectification dengan garis horizontal](docs/images/rectification.png)

Garis horizontal membantu inspeksi visual. Bukti numerik kesejajaran dihitung terpisah dari korespondensi sudut chessboard pada bagian hasil kalibrasi.

### Disparity

![Disparity relatif frame 533; area invalid berwarna hitam](docs/images/disparity.png)

Warna menunjukkan disparity relatif, bukan legenda jarak dalam cm. Piksel hitam ditandai invalid. Area tanpa tekstur, oklusi dan pantulan dapat menimbulkan kesalahan pencocokan.

### Pengukuran tubuh dan objek

![Contoh pengukuran tubuh frame 476](docs/images/tinggi_badan.png)

Contoh tubuh frame 476: tinggi 180,07 cm; Z median sekitar 358,15 cm. Frame ini lebih jauh daripada sebagian frame lainnya; jangan menganggap semua pengulangan dilakukan pada jarak sama.

![Contoh pengukuran objek frame 533](docs/images/objek.png)

Contoh objek frame 533: lebar 18,29 cm, tinggi 24,12 cm; Z median sekitar 248,10 cm. Tubuh dan objek diukur memakai ROI terpisah.

## 4. Hasil pemeriksaan kalibrasi terbaru

| Parameter | Hasil |
|---|---:|
| Pasangan terdeteksi | 30 / 30 |
| RMS kamera pertama | 0,166831 px |
| RMS kamera kedua | 0,166249 px |
| RMS stereo | 0,341634 px |
| Baseline hasil kalibrasi | 9,978681 cm |
| Rata-rata selisih vertikal setelah rectification | 0,309271 px |
| Median selisih vertikal | 0,275993 px |
| Persentil ke-95 selisih vertikal | 0,714334 px |
| Selisih vertikal maksimum | 1,184906 px |

Parameter hasil hitung ulang cocok dengan file kalibrasi yang diperiksa. Evaluasi ini menggunakan **gambar kalibrasi yang sama**, sehingga bukan validasi independen dan tidak membuktikan akurasi ukuran fisik pada semua video.

- [Laporan pemeriksaan kalibrasi](results/calibration_review_papan01_12.md)
- [Salinan kalibrasi dataset terbaru](results/calibration_papan01_12.npz)

## 5. Evaluasi tinggi badan

Tinggi manual: **179 cm**, sesuai koreksi terakhir pengguna. Hasil program lama dipertahankan; galat dihitung ulang.

| Frame | Tinggi program (cm) | Galat absolut (cm) | Galat (%) |
|---|---:|---:|---:|
| 110 | 177.72 | 1.28 | 0.72 |
| 121 | 180.15 | 1.15 | 0.64 |
| 143 | 179.26 | 0.26 | 0.14 |
| 476 | 180.07 | 1.07 | 0.60 |

Rata-rata tinggi 179.30 cm; MAE 0.94 cm; MAPE 0.53%.

ROI frame 110, 121, dan 143 menyentuh tepi bawah gambar. Hasil tersebut tetap dilaporkan, tetapi bukan bukti pengukuran seluruh tubuh yang valid. Frame 476 memiliki ruang di bawah kaki. [Evaluasi tubuh terperinci](results/evaluation_tubuh.md).

## 6. Evaluasi objek

Ukuran manual: tinggi **23,6 cm**, lebar **17 cm**.

| Frame | Tinggi (cm) | Galat tinggi (%) | Lebar (cm) | Galat lebar (%) |
|---|---:|---:|---:|---:|
| 533 | 24,12 | 2,18 | 18,29 | 7,61 |
| 540 | 22,01 | 6,75 | 17,21 | 1,21 |
| 599 | 23,18 | 1,77 | 17,93 | 5,50 |
| 643 | 23,13 | 1,98 | 18,14 | 6,72 |
| 708 | 22,63 | 4,12 | 17,18 | 1,07 |

| Ringkasan | Tinggi | Lebar |
|---|---:|---:|
| Rata-rata program | 23,01 cm | 17,75 cm |
| MAE | 0,79 cm | 0,75 cm |
| Rata-rata galat persentase absolut | 3,36% | 4,42% |

Galat absolut = |hasil − manual|. Galat persen = 100 × galat absolut / manual. Statistik dihitung dari angka penuh CSV, lalu dibulatkan untuk tabel. MAE adalah rata-rata galat tiap pengulangan; dapat berbeda dari selisih rata-rata hasil terhadap ukuran manual.

- [Evaluasi objek terbaru](results/evaluation_objek_terbaru.md)
- [CSV pengukuran sumber, sesi 06:10](results/measurements_final.csv)
- [Ukuran manual yang dikonfirmasi](data/ukuran_manual.json)

Dimensi ketebalan/sisi yang tidak terlihat belum dievaluasi. Kedalaman berasal dari stereo, sedangkan laporan jarak meteran 260–280 cm belum dipasangkan dengan frame dan acuan geometris tertentu; akurasi jarak belum dinyatakan sebagai persentase.

## 7. Instalasi dan penggunaan

Buka PowerShell di folder repository yang memuat main.py, bukan folder induknya:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

| Menu | Fungsi |
|---|---|
| 1 | Buka dua kamera, indikator chessboard, simpan pasangan gambar |
| 2 | Kalibrasi menggunakan folder sesi dan ukuran papan |
| 3 | Rekam video stereo subjek |
| 4 | Ukur video dengan drag kotak |
| 5 | Evaluasi CSV dengan label ukuran dan pembanding manual |
| 6 | Alat tambahan untuk satu perangkat SBS dan ekstraksi frame |
| 8 | Latihan membuka/merekam satu webcam |
| 9 | Demo tracking: pilih satu webcam atau stereo |
| 10 | Tracking tubuh dan objek otomatis pada video rekaman |
| 0 | Keluar |

### A. Menentukan kamera

Tutup aplikasi lain yang memakai kamera. Uji indeks melalui menu 8; nomor 0/1/2 tidak otomatis berarti kiri/kanan. Tutup salah satu lensa sebentar untuk mengenali perangkat. Masukkan dua indeks berbeda untuk dua perangkat stereo. Kamera virtual juga dapat muncul. Jika gagal, coba backend dshow/msmf/auto yang tersedia di menu webcam.

### B. Pengambilan chessboard dan kalibrasi

1. Pasang kedua kamera dengan stabil; pertahankan posisi relatif, fokus, zoom, resolusi serta urutannya.
2. Menu 1: isi indeks, folder sesi baru, serta jumlah sudut dalam papan yang benar.
3. Periksa grid dan status kedua kamera. S menyimpan pasangan bila pola terdeteksi di keduanya. Targetkan 20–30 pose bervariasi: tengah, tepi, dekat–jauh, miring ke beberapa arah.
4. Indikator area papan, ketajaman dan margin tepi merupakan panduan heuristik; bukan nilai mutu kalibrasi baku.
5. Q kembali ke menu. Menu 2: masukkan folder yang benar-benar berisi gambar left/right, jumlah sudut dalam, dan sisi kotak dalam cm dengan desimal titik, misalnya 2.4.
6. Tunggu hasil RMS dan baseline. File aktif tersimpan sebagai calibration.npz. Simpan salinan tiap konfigurasi sebelum kalibrasi sesi lain, karena file aktif dapat ditimpa.

Contoh dataset ini: folder data/sessions/papan01_12, sudut dalam 9 × 6, sisi 2.4 cm. Jangan menyalin angka pola jika papan yang digunakan berbeda.

### C. Perekaman subjek

Menu 3, gunakan indeks dan konfigurasi kamera yang sama. Pilih folder baru. R mulai rekam, Q selesai. Pastikan kepala hingga telapak kaki memiliki ruang di dalam gambar KEDUA kamera. Pegang objek bertekstur; hindari menutupi ujungnya dengan tangan. Diam 5–10 detik, putar objek untuk sisi lain, lalu diam kembali. Ukur tubuh dan dimensi benda secara manual serta dokumentasikan dengan meteran.

Dua perangkat dibaca berpasangan dengan grab/retrieve. Ini **tidak menjamin sinkronisasi exposure**; gunakan dukungan sinkronisasi perangkat lab. Waktu host pada CSV bukan waktu exposure kamera.

### D. Pengukuran video

Menu 4: pilih video stereo. SPASI menjeda, lalu drag kotak rapat mengikuti target dan ENTER untuk menghitung. Pada hasil: ENTER menyimpan/lanjut, R memilih ulang, ESC membatalkan. ESC saat pemutaran mengakhiri sesi. Setiap hasil tersimpan langsung pada outputs/measurements_box_<waktu>.csv beserta gambar bukti.

Ukur tubuh dan objek terpisah. Lebar adalah sisi horizontal ROI, tinggi adalah sisi vertikal. Gunakan frame ketika permukaan objek menghadap kamera. Lakukan beberapa pengulangan dan jangan memilih hasil hanya karena angkanya paling dekat dengan ukuran manual.

Untuk mencoba salinan kalibrasi yang disertakan dengan video dataset baru yang Anda sediakan:

```powershell
py src/measure.py data/sessions/subjek01_2/stereo.avi --calibration results/calibration_papan01_12.npz
```

Video tidak disertakan langsung dalam Git; perintah di atas memerlukan berkas video tersebut pada lokasi lokal yang sesuai. Menu 4 menggunakan calibration.npz aktif, bukan otomatis salinan di results.

### E. Evaluasi

Isi CSV berformat label,manual_cm,program_cm. Gunakan desimal titik, satu baris per dimensi/pengulangan. Contoh evaluasi dataset terbaru yang sudah tersedia:

```powershell
py src/evaluate.py data/evaluation_tubuh.csv --out results/evaluation_tubuh.md
py src/evaluate.py data/evaluation_objek_terbaru.csv --out results/evaluation_objek_terbaru.md
```

## Tracking otomatis pada rekaman (menu 10)

```powershell
.\.venv\Scripts\python.exe src/contour_height.py data/sessions/subjek01_2/stereo.avi --calibration results/calibration_papan01_12.npz
```

Unduh AVI dari tautan di atas dan tempatkan di lokasi tersebut. Menu 10 memakai `calibration.npz` aktif; untuk checkout baru salin `results/calibration_papan01_12.npz` ke `calibration.npz`, atau gunakan perintah eksplisit di atas. Bobot PPHumanSeg sudah disertakan pada `models/`; inferensi memakai OpenCV DNN dan NumPy, tanpa framework ML lain. [Sumber dan lisensi model](models/README.md).

![Contoh tracking tubuh dan kotak otomatis](docs/images/tracking_otomatis.png)

Seluruh 1.008 frame diproses. Pengukuran tinggi baru tersedia pada 91 frame; 763 frame berstatus CLIPPED. Median tinggi mentah 175,60 cm, MAE 8,10 cm terhadap 179 cm. Nilai median valid terakhir 180,79 cm **bukan** bukti galat rata-rata 1,79 cm; angka terakhir ditampilkan dengan label saat frame baru tidak dapat diukur. Kotak menghasilkan estimasi pada 293 frame, dengan median sisi muka 17,79 × 22,56 cm. Median tersebut tidak mewakili galat setiap frame.

- [CSV tracking lengkap](results/tracking_tubuh_objek.csv)
- [Evaluasi tracking otomatis](results/tracking_tubuh_objek_terbaru.md)
- [Panduan dan keterbatasan](TRACKING_TINGGI.md)

## 8. Demo tracking dan rekaman langsung

**Demo satu webcam:** menu 9 → mode 1. S memilih ROI dengan drag/ENTER, C menghapus target, Q/ESC keluar. Hanya tracking dan ukuran kotak dalam piksel; tidak menghasilkan jarak atau ukuran nyata.

**Demo stereo:** menu 9 → mode 2, gunakan konfigurasi sama dengan kalibrasi aktif. S memilih target, ENTER mengonfirmasi, R mulai/stop rekaman, Q selesai. Tampilan menunjukkan status tracking, Z median, estimasi ukuran dan FPS. Data disimpan ke data/sessions/live_<waktu>:

| File | Isi |
|---|---|
| stereo.avi | Pasangan asli SBS, belum direktifikasi; bisa digunakan di menu 4 |
| tracking.avi | Tampilan kamera pertama setelah rectification dengan indikator |
| tracking.csv | Timestamp host, status, skor template, depth dan ukuran jika valid |
| calibration_used.npz | Parameter yang dipakai pada sesi |
| session.txt | Indeks kamera dan keterangan perekaman |

Tracker menggunakan template matching OpenCV setelah inisialisasi manual. Ini bukan deteksi orang otomatis. Kotak tetap ukurannya dalam piksel: hanya gerakan translasi lambat yang menjadi sasaran demo awal. Perubahan jarak, rotasi, oklusi atau latar mirip dapat menyebabkan kehilangan target/drift; pilih ulang dengan S. Skor template bukan probabilitas kebenaran. Jika depth invalid, program tidak menyediakan ukuran yang valid.

Pemilihan ROI menjeda pengambilan frame. Video memakai FPS nominal; durasi dapat berbeda dari waktu nyata jika pemrosesan lambat. Timestamp host membantu meninjau waktunya. Kode demo rekaman telah diperiksa sintaks/pemanggilannya; pengujian langsung seluruh skenario demo belum terdokumentasi. Input utama tugas tetap video rekaman.

## 9. Urutan demonstrasi presentasi

1. Perlihatkan dua kamera, chessboard, ukuran kotak serta pengukuran manual tubuh/objek.
2. Tampilkan grid chessboard dan tabel hasil kalibrasi.
3. Buka menu 4 dengan video dataset baru yang cocok dengan kalibrasinya.
4. Tunjukkan pasangan rectification dan disparity, lalu ukur tubuh dan objek secara terpisah.
5. Tampilkan semua pengulangan evaluasi dan jelaskan galat serta keterbatasan.
6. Jika perangkat tersedia, tambahkan demo tracking stereo; jangan mengubah konfigurasi kamera tanpa kalibrasi ulang.

## 10. Struktur repository

| Lokasi | Isi |
|---|---|
| main.py | Menu terpadu |
| src/calibrate.py, calibration_io.py | Kalibrasi dan pembacaan parameter |
| src/capture_dual.py | Pengambilan dua kamera dan indikator chessboard |
| src/measure.py | Pengukuran video dengan ROI |
| src/evaluate.py | Perhitungan galat |
| src/demo_tracking.py, demo_webcam.py | Demo tracking stereo/webcam |
| tools/ | Perekam SBS, ekstraksi frame, pemeriksaan dataset kalibrasi |
| docs/images/ | Bukti gambar yang ditampilkan pada README |
| data/ | CSV pembanding; data/sessions berisi rekaman lokal dan diabaikan Git |
| outputs/ | Hasil kerja lokal, diabaikan Git |
| results/ | Bukti terpilih, kalibrasi dan evaluasi terbaru |
| laporan.md | Laporan eksperimen berdasarkan data yang tersedia |
| src/contour_height.py, stereo_subject.py | Tracking tubuh dan objek otomatis |
| models/ | Bobot segmentasi dan lisensi |

Panduan lama pada docs dapat memuat nomor menu/perintah sebelum perapian; gunakan README ini sebagai alur terbaru. Dataset lama tetap terpisah dari evaluasi terbaru. Jangan mencampur video dan kalibrasi dari konfigurasi berbeda.

## 11. Keterbatasan dan pekerjaan tersisa

- Kamera adalah properti lab; FPS nominal berkas 30. Metode sinkronisasi exposure serta bukti pengukuran manual belum terdokumentasi lengkap.
- Ketepatan kalibrasi dinilai pada data pelatihan yang sama; perlu pengujian independen untuk klaim lebih luas.
- Tinggi tubuh pada ROI yang menyentuh tepi frame memerlukan pemeriksaan keterlihatan kaki.
- Pengukuran bergantung pada ROI, tekstur, depth, orientasi dan asumsi permukaan menghadap kamera.
- Belum mengevaluasi dimensi objek yang tidak terlihat dan galat jarak per frame terhadap meteran.
- Periksa akses tautan tanpa login dan lengkapi bukti yang masih terbuka pada [audit](AUDIT_KELENGKAPAN.md).

Referensi struktur alur kerja yang ditinjau: https://github.com/Christopher-5024241028/FP2PCV. Hasil eksperimen dan gambar di README ini berasal dari dataset lokal proyek Dzaky Haady.

**Deadline sesuai instruksi awal:** 7 Desember 2026, pukul 20.00 WIB.
