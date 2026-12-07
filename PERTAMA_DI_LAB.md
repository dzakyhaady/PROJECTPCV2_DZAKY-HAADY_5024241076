# Langkah pertama saat giliran kamera

1. Sambungkan kedua kamera dan tutup aplikasi lain yang memakainya.
2. Buka terminal di folder proyek, jalankan py main.py, pilih 7 untuk DUA perangkat terpisah. Jika perangkat menghasilkan SBS dari satu indeks, gunakan menu 1/4 yang lama.
3. Masukkan indeks kamera, biasanya 0 dan 1 atau 1 dan 2 jika webcam laptop menjadi indeks 0. Masukkan folder sesi BARU setiap menjalankan perekam. Folder tidak ditimpa.
4. Periksa tampilan kiri/kanan. Tutup lensa kiri sesaat untuk memastikan label. Kedua resolusi aktual harus sama. Jangan menukar urutan setelah kalibrasi.
5. Tanyakan cara sinkronisasi perangkat kepada petugas. Program membuka keduanya dan melakukan grab/retrieve berpasangan, tetapi ini tidak menghasilkan hardware synchronization. Untuk subjek bergerak, gunakan sinkronisasi lab. Untuk pengambilan diam, tetap periksa kecocokan waktu dan tahan pose.
6. Pegang chessboard diam pada 20–30 pose bervariasi. Tekan S sekali untuk setiap pose. Nama pasangan sama di folder left dan right. Ukur sisi kotak dan catat sudut dalam. Tekan Q setelah selesai.
7. Jalankan kalibrasi. CONTOH di bawah memakai 9x6 sudut dalam dan kotak 2.5 cm; GANTI sesuai papan nyata:

```powershell
py calibrate.py --left data/sessions/lab01/left --right data/sessions/lab01/right --cols 9 --rows 6 --square-cm 2.5
```

8. Jangan menggeser kamera/fokus/resolusi. Buka menu 7 lagi dengan indeks sama dan nama sesi BARU, misalnya data/sessions/subjek01. Tekan R untuk mulai merekam; berdiri diam dengan seluruh tubuh terlihat sambil memegang objek; putar objek, lalu diam kembali. Q selesai. Video SBS tersimpan sebagai stereo.avi.
9. Uji ukuran sebelum kamera dikembalikan:

```powershell
py measure.py data/sessions/subjek01/stereo.avi
```

SPASI jeda, klik dua ujung ukuran, ESC batal/keluar. Bandingkan dengan meteran. Simpan bukti, kalibrasi, video asli, CSV dan ukuran manual. Jika gagal rectification/depth, perbaiki data saat di lab.

Opsional deteksi chessboard saat mengambil pasangan (angka wajib disesuaikan):

```powershell
py capture_dual.py --left 0 --right 1 --session data/sessions/papan02 --cols 9 --rows 6
```

Skrip belum diuji pada kamera laboratorium. frame_times.csv mencatat waktu pengembalian grab di komputer, bukan timestamp exposure. Rekaman AVI memakai FPS nominal, bukan jaminan frame rate aktual. Video perlu diperiksa ulang. Data sesi besar diabaikan Git; cantumkan tautan video dan salin bukti yang dipilih ke results.
