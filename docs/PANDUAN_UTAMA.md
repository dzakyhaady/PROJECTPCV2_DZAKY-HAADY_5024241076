# Panduan utama setelah perapian

Jalankan py main.py dari folder proyek. Gunakan menu 1–5 secara berurutan. Semua kode pemrosesan berada di src; tools hanya jalur alternatif.

1. Menu 1 membuka dua kamera. Isi indeks kiri/kanan dan folder sesi baru. Periksa urutan dengan menutup salah satu lensa. Tekan S untuk 20–30 pose chessboard tajam dan bervariasi; Q selesai. Kedua kamera harus melihat pola lengkap. Jangan geser kamera atau ubah fokus/resolusi sesudahnya.
2. Menu 2: masukkan folder sesi tadi, jumlah sudut DALAM kolom/baris dan panjang sisi kotak yang diukur dalam cm. Hasil calibration.npz tersimpan di akar proyek. Catat RMS dan baseline. Jangan lanjut bila kalibrasi gagal.
3. Menu 3: isi indeks kamera yang sama serta folder sesi baru. R mulai; rekam tubuh utuh dan objek bertekstur pada pose diam, putar untuk sisi lain lalu diam. Q selesai.
4. Menu 4: pilih stereo.avi dari sesi subjek tadi. SPASI jeda dan klik dua ujung dimensi. Catat label dan nomor frame. Bandingkan sementara dengan meteran sebelum mengembalikan kamera. Simpan bukti rectification, disparity dan ukuran. Periksa selisih y ciri korespondensi, bukan garis horizontal saja.
5. Isi data/evaluation.csv dengan label,manual_cm,program_cm dari data nyata lalu pilih menu 5. Lengkapi laporan.md, bukti results dan tautan video pada README.

Menu 6 menyediakan alat opsional. Jika hanya satu perangkat mengeluarkan SBS, rekam dengan alat SBS, ekstrak ke data/calibration, kemudian pilih menu 2 dengan folder sesi data/calibration. Pilih lokasi video yang sesuai di menu 4.

Panduan lain di folder ini adalah arsip detail dari sebelum perapian: nomor menu dan lokasi skrip lamanya dapat berbeda. Ikuti menu dan panduan utama ini untuk penggunaan terbaru. Perintah langsung kini harus diawali src/ atau tools/ sesuai letak skrip.

Dua kamera terbuka bersamaan belum menjamin exposure sinkron. Pastikan dukungan perangkat bersama petugas. Skrip belum diuji pada kamera lab. Sintaks dan pemanggilan dasar diperiksa terpisah.
