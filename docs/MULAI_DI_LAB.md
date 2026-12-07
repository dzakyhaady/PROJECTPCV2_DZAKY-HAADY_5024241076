# Panduan cepat sesi laboratorium

Status: alat bantu disiapkan; belum diuji dengan kamera lab. Pemilihan titik pengukuran masih manual. Pastikan metode ini sesuai penilaian dosen.

## Sebelum berangkat
- Bawa laptop, charger, meteran, objek kotak kaku bertekstur, serta papan chessboard datar dari lab atau hasil cetak. Papan catur fisik tidak diperlukan.
- Ukur sisi kotak dalam cm. Catat sudut DALAM kolom dan baris. Contoh 10x7 kotak berarti 9x6 sudut dalam.
- Ukur tinggi badan dan dimensi objek. Siapkan ruang penyimpanan untuk AVI yang dapat berukuran besar.
- Buka terminal pada folder yang memuat skrip proyek, lalu jalankan:

```powershell
python -m pip install -r requirements.txt
```

## 1. Periksa kamera sebelum merekam
Tanyakan format keluaran kamera kepada petugas. Skrip perekam berikut untuk SATU perangkat yang menghasilkan SBS horizontal. Jika keluar dua perangkat terpisah, gunakan perekam tersinkron milik lab; skrip ini belum mendukungnya. Jangan menganggap dua webcam biasa tersinkron.

```powershell
python record_stereo.py --camera 0 --width 1280 --height 480 --out data/videos/chessboard_sbs.avi
```

Jika perangkat salah, tutup lalu coba --camera 1. Lebar/tinggi di atas hanya permintaan; periksa resolusi aktual di layar. Pastikan dua pandangan terlihat dan urutan kiri/kanannya benar. Kamera dapat mengabaikan permintaan resolusi. Jangan merekam jika hanya satu pandangan yang terlihat. Tekan R untuk mulai, Q untuk selesai. Skrip tidak menimpa file yang sudah ada.

## 2. Rekam chessboard
Ambil sekitar 20–30 pose berbeda dengan pola lengkap di kedua kamera. Tahan setiap pose sekitar 1–2 detik, variasikan dekat/jauh, miring, serta lokasi tengah/tepi. Hindari gerakan cepat dan blur. Jangan mengubah fokus, zoom, posisi lensa atau resolusi selama sesi.

```powershell
python extract.py data/videos/chessboard_sbs.avi --every 30
python calibrate.py --cols 9 --rows 6 --square-cm 2.5
```

GANTI 9, 6, dan 2.5 sesuai papan Anda. Folder ekstraksi harus berisi satu sesi saja. Catat RMS kiri/kanan/stereo dari terminal. Minimal 12 pasangan terdeteksi diwajibkan program; targetkan 20–30 pasangan bervariasi. RMS dan jumlah pasangan saja belum menjamin pengukuran akurat. Periksa rectification dan objek pembanding sebelum meninggalkan lab.

## 3. Rekam subjek pada konfigurasi yang sama

```powershell
python record_stereo.py --camera 0 --width 1280 --height 480 --out data/videos/subject_sbs.avi
python measure.py data/videos/subject_sbs.avi
```

Seluruh kepala hingga telapak kaki harus terlihat pada KEDUA kamera. Berdiri tegak dan diam beberapa detik sambil memegang objek bertekstur. Rekam beberapa jarak bila memungkinkan. Hindari objek polos/mengilap dan latar tanpa tekstur. Kedua video harus memiliki resolusi aktual yang sama.

## 4. Periksa sebelum mengembalikan kamera
- Tampilan rectification: ciri sama berada pada baris yang hampir sama. Simpan bukti dan catat selisih y; garis bantu saja bukan bukti.
- SPASI menjeda; klik dua titik untuk ukuran. ESC membatalkan/keluar. Ukur kepala–kaki dan dimensi objek yang terlihat. Titik harus memiliki depth valid; batas siluet rentan bercampur latar.
- Bandingkan sementara dengan meteran. Jika selisih besar atau depth kosong, perbaiki data selagi kamera tersedia. Jangan menyesuaikan angka agar cocok.
- Catat label setiap ukuran dan nomor frame; CSV belum memiliki label otomatis. Ambil tiga pengulangan tiap dimensi.
- Simpan rekaman asli, calibration.npz, catatan RMS, CSV dan gambar outputs. Buat salinan cadangan.

## Catatan sesi untuk diisi
Nama/NRP: Dzaky Haady / 5024241076
Tanggal: ...
Model kamera dan indeks perangkat: ...
Resolusi aktual per kamera / FPS: ...
Sudut dalam kolom x baris: ...
Sisi kotak (cm): ...
Tinggi badan manual (cm): ...
Objek / panjang / lebar / tinggi manual (cm): ...
Urutan kiri–kanan sudah diperiksa: ...
RMS kiri / kanan / stereo (px): ...
Jumlah pasangan valid: ...
Tautan video dan hasil: ...

Jika kamera atau sesi berubah, lakukan kalibrasi ulang. YAML teman hanya referensi dan tidak menggantikan kalibrasi pribadi.
