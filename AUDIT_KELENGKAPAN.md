# Audit kelengkapan terhadap instruksi dosen

Ditinjau pada 17 Desember 2026 berdasarkan instruksi yang diberikan pengguna, isi repository lokal, rekaman lokal dan metadata tautan Drive. Tidak ada rubrik penilaian rinci, sehingga nilai maksimal tidak dapat dijamin.

| Ketentuan | Bukti yang tersedia | Status / pekerjaan tersisa |
|---|---|---|
| Stereo camera lab | Pengguna menyatakan perangkat properti lab | Sesuai keterangan pengguna; merek/model tidak perlu ditebak. Foto alat/setup akan memperkuat bukti. |
| Kalibrasi chessboard sendiri | 30 pasangan, parameter NPZ, RMS, foto chessboard dan tautan folder | Tersedia. Hubungan folder Drive dengan sesi papan01_12 belum diperiksa file demi file. |
| Video sendiri sambil memegang objek | AVI identik dengan video lokal subjek01_2 berdasarkan MD5 | Tersedia. MP4 versi pengguna belum dibandingkan dengan AVI. |
| Hanya OpenCV dan NumPy | requirements dan impor program; model dijalankan cv.dnn | Tersedia. Jelaskan bahwa bobot pralatih adalah aset model, bukan framework tambahan. |
| Input video | Program membaca stereo.avi melalui VideoCapture | Tersedia. Kalibrasi memakai gambar diperbolehkan oleh uraian tugas. |
| Rectification dan bukti baris | Gambar serta mean/median/P95 selisih y sudut | Tersedia; validasi masih pada gambar kalibrasi yang sama. |
| Disparity dan jarak subjek/objek | StereoSGBM, Q, Z pada CSV/overlay | Implementasi tersedia; pembanding jarak manual per frame belum lengkap. |
| Tinggi orang dalam cm | ROI manual dan tracking; CSV dan evaluasi terhadap 179 cm | Ada, tetapi tracking hanya 91/1.008 frame menghasilkan pengukuran baru. 763 frame terpotong. |
| Dimensi objek sejauh terlihat | Lebar/tinggi muka, dimensi sisi pendek/panjang otomatis | Ada untuk dua sisi terlihat. Ketebalan belum dievaluasi; jelaskan batas visibilitas atau tambahkan orientasi lain yang nyata. |
| Evaluasi dengan ukuran asli | CSV pengulangan, galat absolut/persen, laporan | Tersedia; foto meteran/penggaris sebagai bukti belum ditampilkan. |
| Laporan dan video pada README | laporan.md telah diisi, empat tautan Drive tercantum | Tersedia; akses tanpa login belum terverifikasi. |
| Individu | Identitas Dzaky Haady / 5024241076 | Tercantum pada README/laporan. |

## Prioritas untuk memperkuat hasil

1. **Rekam ulang bagian pengukuran tubuh secara utuh**, bila masih memungkinkan. Kepala dan telapak kaki harus masuk kedua kamera dengan ruang di atas/bawah, berdiri tegak dan diam. Ini perbaikan paling berdampak karena menyangkut inti pengukuran, bukan tampilan README.
2. **Lampirkan bukti ukuran manual** tinggi 179 cm serta objek 17 × 23,6 cm dengan meteran/penggaris dan titik ukur jelas. Jangan membuat bukti atau nilai baru tanpa pengukuran nyata.
3. **Uji pada beberapa jarak yang dicatat**, minimal beberapa pengulangan per ukuran. Laporkan semua hasil dan sebaran; frame berurutan bukan percobaan independen. Ukur jarak dengan titik acuan yang dijelaskan, lalu pasangkan dengan frame dan Z kamera.
4. **Tunjukkan sisi objek lainnya jika terlihat**. Jika ketebalan tidak terlihat/tertutup, jelaskan; jangan mengklaim sudah mengukur tiga dimensi.
5. **Pastikan izin tautan Drive untuk dosen**. Metadata dapat dibaca oleh akun terhubung, tetapi tidak membuktikan tautan publik. Periksa lewat jendela tanpa login atau akun dosen.
6. **Perjelas pengambilan kalibrasi/setup**: tambahkan foto pasangan kamera lab terpasang stabil dan variasi pose papan bila bukti tersebut tersedia. Video chessboard terpisah baik sebagai pendukung, tetapi uraian tugas juga mengizinkan pengambilan gambar kalibrasi.

## Koreksi yang sudah dilakukan

Tautan Drive memakai URL HTTPS biasa agar berfungsi di GitHub; AVI dilabeli sebagai video subjek berdasarkan checksum. Tinggi acuan diseragamkan menjadi 179 cm dan tabel galat ROI dihitung ulang. Metode manual dan otomatis dibedakan; kegagalan tracking tetap dilaporkan. Laporan template diganti laporan berdasarkan data yang tersedia. Deadline mengikuti instruksi asli: 7 Desember 2026 pukul 20.00 WIB; tanggal 13 Desember di README lama tidak didukung instruksi yang diberikan.

Repository sudah memuat alur utama tugas dan dokumen pendukung, tetapi kualitas pengukuran tubuh, bukti manual, dan evaluasi jarak masih perlu diperkuat. Kelengkapan file tidak sama dengan akurasi hasil atau jaminan nilai.
