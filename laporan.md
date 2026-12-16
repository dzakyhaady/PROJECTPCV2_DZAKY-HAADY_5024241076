# Laporan Proyek 2 — Pengukuran Subjek dan Objek dengan Stereo Camera

**Nama:** Dzaky Haady  
**NRP:** 5024241076  
**Mata kuliah:** Pengolahan Citra dan Video  
**Pengerjaan:** individu

## 1. Tujuan

Mengestimasi tinggi orang serta ukuran bidang muka objek yang dipegang dari video stereo, menggunakan kalibrasi chessboard sendiri, rectification, disparity dan rekonstruksi 3D. Estimasi dibandingkan dengan ukuran manual. Dataset berasal dari stereo camera milik laboratorium.

## 2. Perangkat dan data

Resolusi tiap pandangan 640 × 480 piksel, format SBS 1280 × 480, FPS nominal video 30. Kamera dibaca sebagai dua perangkat dengan grab/retrieve. Cara ini mengurangi jeda perangkat lunak, tetapi tidak membuktikan sinkronisasi exposure. Merek/model tidak dicatat; perangkat merupakan properti lab sesuai keterangan pengguna.

Papan memiliki 9 × 6 sudut dalam, sisi kotak 2,4 cm. Terdapat 30 pasangan chessboard valid pada sesi papan01_12. Tinggi manual terbaru 179 cm. Dimensi muka objek yang sebelumnya dicatat adalah lebar 17 cm dan tinggi 23,6 cm. Bukti foto pengukuran meteran belum disertakan dalam dokumentasi yang telah ditinjau.

Foto/frame chessboard: [folder kalibrasi](https://drive.google.com/drive/folders/15ftZgv83ReGmCQotztRA3U5NVk6AAOwe?usp=sharing). Video subjek: [AVI asli](https://drive.google.com/file/d/1UPlhYCIRjeRCQE7iW1TsZmICqrMeuzbx/view?usp=sharing), [MP4 yang diberikan pengguna](https://drive.google.com/file/d/1TjZcQOnr4VIy3AJL39pv1lXRh0OkcxTW/view?usp=sharing). Demonstrasi hasil: [tracking.mp4](https://drive.google.com/file/d/1mHFBkh8fndh2IvWJboIsgKx2pNF7y7ky/view?usp=sharing).

AVI Drive identik dengan berkas lokal subjek01_2 berdasarkan MD5. Isi/versi MP4 sumber dan hasil Drive belum dibandingkan frame demi frame dengan keluaran lokal. Video chessboard terpisah belum diidentifikasi; proses kalibrasi dalam proyek menggunakan pasangan gambar, sedangkan input pengukuran berupa video sesuai tugas.

## 3. Metode

Sudut dalam chessboard dideteksi pada pasangan gambar, lalu OpenCV mengestimasi intrinsics/distorsi tiap kamera dan transformasi stereo. Ukuran kotak dalam cm menentukan skala rekonstruksi. Rectification membentuk pasangan epipolar horizontal. StereoSGBM menghasilkan disparity; matriks Q merekonstruksi koordinat 3D. Kedalaman mengikuti hubungan Z = fB/d, dengan tanda mengikuti konfigurasi stereo.

Mode manual menggunakan ROI dan median depth bagian tengah, kemudian W = w_px Z/fx dan H = h_px Z/fy. Asumsinya bidang hampir sejajar kamera. Mode otomatis memakai PPHumanSeg melalui cv.dnn untuk memisahkan manusia, memilih kandidat di tengah gambar, lalu mengambil depth lokal dekat kepala dan kaki. Titik piksel diproyeksikan ke 3D memakai intrinsics hasil rectification; tinggi adalah jarak Euclidean dua titik tersebut. Median hingga 60 hasil valid menstabilkan tampilan. Pada frame yang tidak bisa diukur, nilai terakhir diberi label dan tidak dihitung sebagai pengukuran baru.

Objek merah/kuning di sekitar tangan dipilih melalui segmentasi warna, morfologi, pengelompokan bagian warna, bentuk persegi panjang dan kecocokan depth dengan tubuh. Ukuran bidang mukanya diperkirakan dari persegi panjang berotasi dan median depth. Ketebalan tersembunyi tidak dihitung. Pemrosesan menggunakan OpenCV dan NumPy; model pralatih beserta lisensi tersedia pada [models](models/README.md).

## 4. Kalibrasi dan rectification

| Parameter | Nilai |
|---|---:|
| Pasangan valid | 30 |
| RMS kamera pertama | 0,166831 px |
| RMS kamera kedua | 0,166249 px |
| RMS stereo | 0,341634 px |
| Baseline | 9,978681 cm |
| Mean selisih baris rectified | 0,309271 px |
| Median selisih baris | 0,275993 px |
| P95 selisih baris | 0,714334 px |
| Maksimum selisih baris | 1,184906 px |

Angka diambil dari [pemeriksaan kalibrasi](results/calibration_review_papan01_12.md) pada gambar kalibrasi yang sama, bukan validasi independen. RMS piksel bukan galat ukuran cm. Kesejajaran didukung korespondensi sudut dan selisih baris numerik, bukan garis bantu semata.

![Chessboard](docs/images/chessboard_tracking.png)
![Rectification](docs/images/rectification.png)
![Disparity](docs/images/disparity.png)

## 5. Hasil pengukuran

Hasil manual berbantuan ROI dan tracking otomatis dilaporkan terpisah karena metode serta kriteria frame berbeda. Evaluasi ROI tubuh telah dihitung ulang memakai 179 cm, tanpa mengganti hasil program. Tabel tiap pengulangan serta statistik tersedia pada [README](README.md#5-evaluasi-tinggi-badan) dan [evaluasi tubuh](results/evaluation_tubuh.md). ROI frame 110, 121 dan 143 menyentuh batas bawah gambar; hasilnya tidak dapat dianggap bukti pengukuran tubuh lengkap.

Lima pengulangan ROI objek menghasilkan rata-rata tinggi 23,01 cm, lebar 17,75 cm, dengan MAE tinggi 0,79 cm dan lebar 0,75 cm. Nilai per pengulangan ada pada [evaluasi objek](results/evaluation_objek_terbaru.md) dan [CSV sumber](results/measurements_final.csv).

Tracking otomatis memproses seluruh 1.008 frame: 91 frame menghasilkan tinggi baru; 763 berstatus CLIPPED, 83 tidak mendapat kandidat, 57 tidak mendapat depth titik ujung, dan 14 depth di luar batas adegan. Median tinggi mentah 175,60 cm, MAE 8,10 cm, rentang 155,40–191,54 cm. Median valid terakhir 180,79 cm dipertahankan ketika tidak ada pengukuran baru. Selisih nilai terakhir terhadap acuan bukan MAE seluruh rekaman.

Objek menghasilkan estimasi pada 293 frame, dengan median sisi pendek 17,79 cm dan panjang 22,56 cm. Statistik median bukan rata-rata galat tiap frame. [Evaluasi lengkap](results/tracking_tubuh_objek_terbaru.md) dan [CSV tracking](results/tracking_tubuh_objek.csv) disertakan agar hasil dapat ditinjau.

![Tracking otomatis](docs/images/tracking_otomatis.png)

Galat absolut = |program − manual|; galat persen = 100 × galat absolut / manual. Untuk jarak, angka 260–280 cm yang pernah disebut belum dipasangkan dengan frame, target dan titik acuan meteran, sehingga akurasi jarak belum dapat dievaluasi secara sah.

## 6. Pembahasan

Kualitas rectification pada data kalibrasi cukup konsisten secara piksel, tetapi tidak menjamin akurasi ukuran di semua kondisi. Pada banyak frame, kaki keluar batas bawah rekaman, sehingga pengukuran tinggi lengkap tidak tersedia. Pose berjalan/membungkuk berbeda dari tinggi berdiri tegak. Depth di rambut, kulit, pakaian polos dan batas siluet rentan salah pencocokan. Gerakan dua kamera tanpa jaminan sinkronisasi exposure juga memengaruhi hasil.

Segmentasi semantik dapat menggabungkan orang yang berdekatan. Deteksi warna objek dapat menyertakan tangan/latar atau kehilangan tepi putih serta bagian yang tertutup. Estimasi muka objek mengasumsikan bidang sejajar kamera dan belum mengoreksi perspektif keluar bidang secara penuh. Dimensi ketiga yang tidak tampak tidak dapat disimpulkan dari dua dimensi muka.

Pengulangan ROI berasal dari frame video yang sama dan tidak sama dengan percobaan independen pada beberapa jarak yang dikontrol. Hasil tracking otomatis yang lebih buruk tetap dilaporkan; tidak diganti dengan hasil ROI yang lebih dekat ukuran manual.

## 7. Kesimpulan

Alur kalibrasi, rectification, disparity, rekonstruksi jarak dan estimasi ukuran telah diimplementasikan dengan OpenCV/NumPy. Pengukuran objek pada ROI memberikan hasil lebih dekat acuan daripada tracking tubuh otomatis pada seluruh rekaman ini. Tracking berguna sebagai demonstrasi, tetapi belum andal sebagai pengukuran tinggi baru pada setiap frame. Perbaikan eksperimen yang paling penting adalah merekam kepala hingga telapak kaki secara utuh, mendokumentasikan pengukuran manual, serta menguji jarak/dimensi pada kondisi yang dikontrol.

## 8. Referensi dan reproduksi

- [Petunjuk menjalankan](README.md#7-instalasi-dan-penggunaan) dan [tracking otomatis](TRACKING_TINGGI.md).
- [PPHumanSeg OpenCV Zoo](https://github.com/opencv/opencv_zoo/tree/main/models/human_segmentation_pphumanseg), lisensi model disertakan.
- Struktur alur repository sebelumnya merujuk [FP2PCV](https://github.com/Christopher-5024241028/FP2PCV); hasil eksperimen yang dicantumkan berasal dari data lokal proyek ini.
