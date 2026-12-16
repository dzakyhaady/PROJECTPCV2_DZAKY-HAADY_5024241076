# Evaluasi tracking tubuh dan objek terbaru



Video: subjek01_2/stereo.avi. Acuan tinggi terbaru: 179 cm.

Keluaran: `outputs\contour_20261217_024936_367889`. Model: PPHumanSeg melalui OpenCV DNN; depth dari kalibrasi lama.



Jumlah frame diproses: 1008.

Status tubuh: {'CLIPPED': 763, 'NO_PERSON': 83, 'ESTIMATE': 91, 'NO_ENDPOINT_DEPTH': 57, 'DEPTH_OUT_OF_SCENE': 14}.

Status objek: {'NOT_VISIBLE': 405, 'NO_PERSON': 83, 'NO_DEPTH': 1, 'NOT_ASSOCIATED': 179, 'DEPTH_SPREAD': 33, 'ESTIMATE': 293, 'DEPTH_OUT_OF_SCENE': 14}.



Median tinggi mentah pada 91 frame ESTIMATE: 175.60 cm.

MAE tinggi mentah terhadap 179 cm: 8.10 cm.

Rentang tinggi mentah: 155.40–191.54 cm.

Median valid terakhir yang ditampilkan: 180.79 cm. Nilai ini dipertahankan dengan label Terakhir valid pada frame tanpa pengukuran baru.



Median sisi objek terlihat: 17.79 × 22.56 cm.

Acuan objek terdahulu: 17 × 23.6 cm.

Nilai ini tidak menjamin seluruh batas muka kotak sudah terdeteksi; tepi warna/putaran/oklusi tangan bisa memperkecil atau memperbesar hasil.



## Batas interpretasi



CLIPPED tetap ditolak: ujung kepala/kaki yang berada di luar rekaman tidak dapat dipulihkan oleh kalibrasi. Inspeksi frame 218, 500, dan 700 memperlihatkan kaki menyentuh atau melewati batas bawah gambar.

Tinggi terakhir bukan pengukuran baru. Statistik tinggi dihitung hanya dari nilai mentah pada frame ESTIMATE, bukan dari pengulangan nilai terakhir.

ESTIMATE adalah lolos heuristik, bukan anotasi kebenaran. Model semantik dapat menggabungkan orang yang berdekatan; objek warna dapat salah terdeteksi; estimasi masih memerlukan peninjauan overlay.

Pemrosesan berjalan dengan OpenCV dan NumPy. Model pralatih dan lisensi ada di models/. Angka 179 cm hanya dibaca oleh skrip evaluasi, bukan skrip pengukuran.

Ukuran objek memakai pendekatan bidang muka sejajar kamera; ketebalan tersembunyi tidak diukur. Kecepatan pemrosesan tidak selalu mencapai FPS nominal video.