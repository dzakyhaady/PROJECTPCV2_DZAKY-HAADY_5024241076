# Pemeriksaan tracking otomatis subjek01_2

Tanggal: 17 Desember 2026. Program memakai OpenCV 4.14 di `.venv`, video `data/sessions/subjek01_2/stereo.avi`, dan `calibration.npz`. SHA256 kalibrasi identik dengan `results/calibration_papan01_12.npz`: `27967361DE3D6AE4A370BC90B7690FC51211B950D74F6F151221F409BECA37E7`.

Seluruh 1.008 frame (30 FPS nominal) berhasil diproses tanpa pemilihan kotak manual. Hasil terakhir disimpan di `outputs/height_20261217_020440_786720/`.

- ESTIMATE: 149 frame (14,8%).
- LOST: 854 frame.
- CLIPPED: 5 frame.
- Rentang estimasi mentah: 111,35–218,05 cm; median 179,47 cm.

Median dekat ukuran manual bukan bukti akurasi: rentang hasil masih lebar dan sebagian besar frame tidak menghasilkan estimasi. Inspeksi gambar menunjukkan detektor/segmentasi belum selalu mengikuti batas kepala dan kaki dengan benar; oklusi, orang lain, perubahan pose, dan tubuh terpotong memengaruhi hasil. Jangan memasukkan semua frame ESTIMATE sebagai data evaluasi valid tanpa meninjau overlay. Metode ini memenuhi alur deteksi otomatis dan penggunaan kalibrasi stereo, tetapi belum menjadi pengukuran tinggi badan otomatis yang andal sepanjang rekaman. Kecepatan proses bervariasi dan dapat lebih lambat daripada 30 FPS.

Video overlay: `tracking.avi`; data lengkap: `height.csv`; contoh tampilan: `sample.jpg`. Hasil uji sebelumnya di folder output lain adalah eksperimen pengembangan dan tidak dipakai sebagai keluaran terakhir.
