# Persiapan Kalibrasi Stereo

Lembar kerja ini dipakai saat sesi kamera laboratorium. Kalibrasi harus dilakukan memakai kamera stereo yang sama dengan kamera untuk merekam subjek.

## Sebelum sesi kamera

- [ ] Chessboard dicetak rata dan tidak melengkung.
- [ ] Jumlah **sudut dalam** sudah dihitung: kolom ____ × baris ____.
- [ ] Panjang satu sisi kotak sudah diukur dengan penggaris: ____ cm.
- [ ] Ruang disk laptop cukup dan Python serta dependensi di `requirements.txt` sudah disiapkan.
- [ ] Rencana format perekaman sudah dipastikan: satu video SBS tersinkron, kamera kiri di kiri dan kanan di kanan. Jika kamera mengeluarkan dua stream terpisah, jangan gabungkan manual; perlu input stereo tersinkron yang sesuai.

## Saat memegang kamera

1. Minta bantuan lab untuk menghubungkan stereo camera dan pastikan preview menunjukkan **dua gambar serentak**. Verifikasi sisi kiri/kanan dan simpan nama/model perangkat.
2. Pilih resolusi dan FPS yang akan dipakai untuk kalibrasi **dan** video subjek. Catat resolusi tiap kamera (lebar × tinggi): ____ × ____; FPS: ____.
3. Pastikan kamera tidak bergerak relatif satu sama lain. Jangan ubah fokus, zoom, resolusi, atau posisi kamera setelah kalibrasi.
4. Rekam chessboard datar dan terlihat utuh di **kedua** view. Ambil 20–30 posisi yang berbeda: tengah, sudut/tepi, dekat/jauh, serta beberapa kemiringan. Tahan papan diam sejenak di tiap posisi agar frame tajam. Gerakkan papan, bukan kamera.
5. Pastikan pattern terlihat dengan jelas dan tidak terlalu kecil, blur, terpotong, atau silau. Rekam sebagai video SBS tersinkron.
6. Sebelum melepas kamera, tinjau videonya dan pastikan kedua view ada serta chessboard masuk ke keduanya pada banyak posisi.

## Setelah sesi: ekstraksi dan kalibrasi

Simpan video chessboard sendiri di `data/videos/`, misalnya `data/videos/chessboard_sbs.mp4`. Dari PowerShell di folder repository:

```powershell
python -m pip install -r requirements.txt
python extract.py data/videos/chessboard_sbs.mp4 --every 20
```

`--every 20` mengambil satu pasangan frame setiap 20 frame video. Jika gerakan saat merekam lambat, boleh rapatkan sampling (misalnya `--every 10`). Frame kiri dan kanan disimpan dengan nama indeks yang sama agar selalu berpasangan. Jangan mencampur frame dari sesi/kamera/resolusi berbeda dalam folder kalibrasi yang sama. Untuk folder sesi lain, gunakan:

```powershell
python extract.py data/videos/chessboard_sbs.mp4 --every 20 --out-dir data/calibration_sesi1
```

Lalu jalankan kalibrasi dengan pola dan ukuran papan **hasil ukur sendiri**:

```powershell
python calibrate.py --left data/calibration/left --right data/calibration/right --cols 9 --rows 6 --square-cm 2.5 --out calibration.npz
```

Angka `9`, `6`, dan `2.5` di atas hanya contoh. Ganti dengan jumlah sudut dalam kolom/baris dan panjang sisi kotak yang dicatat. Program perlu minimal 12 pasangan yang mendeteksi chessboard di kedua gambar; targetkan 20–30 pasangan valid yang bervariasi.

Kalibrasi mencetak jumlah pasangan valid, RMS tiap kamera/stereo dalam piksel, serta baseline dalam cm. Simpan hasil terminal untuk laporan. Bila jumlah pasangan kurang, RMS sangat besar, baseline tidak masuk akal, atau pengukuran gagal, tinjau gambar dan ulangi pengambilan/ekstraksi. Tidak ada ambang RMS tunggal yang menjamin hasil baik; inspeksi rectification dan uji ukuran nyata tetap diperlukan.

## Catatan wajib

- Jangan memakai YAML contoh dari folder `contoh/` sebagai pengganti kalibrasi kamera lab Anda.
- Video subjek harus memakai kamera, resolusi, fokus, zoom, dan susunan kamera yang sama dengan kalibrasi.
- Simpan catatan: jumlah sudut dalam, ukuran kotak, jumlah pasangan terdeteksi, RMS, baseline, resolusi, FPS, tanggal sesi, dan masalah yang terlihat.
