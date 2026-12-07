# Laporan Proyek 2 — Pengukuran Stereo

> Ganti semua petunjuk dalam tanda kurung siku dengan data eksperimen sendiri. Hapus bagian yang tidak relevan. Jangan mengarang hasil.

## Identitas dan tujuan
- Nama/NIM: [isi]
- Tujuan: [isi]

## Perangkat dan data
- Kamera stereo laboratorium/model: [isi]
- Resolusi per kamera dan FPS: [isi]
- Baseline: [isi, jika diketahui]
- Video subjek: [nama berkas atau tautan]
- Objek yang dipegang: [jenis objek]
- Chessboard: [jumlah sudut dalam kolom × baris; panjang sisi dalam cm]
- Jumlah pasangan chessboard terdeteksi: [isi]

## Kalibrasi
Catat RMS kiri, RMS kanan, RMS stereo, dan baseline keluaran program. Jelaskan variasi posisi chessboard serta proses memilih frame.

| Metrik | Nilai |
|---|---:|
| RMS kiri (px) | [ ] |
| RMS kanan (px) | [ ] |
| RMS stereo (px) | [ ] |
| Baseline program (cm) | [ ] |

## Rectification
Lampirkan gambar pasangan rectified. Tunjukkan beberapa ciri yang sama dan selisih baris vertikalnya.

| Ciri korespondensi | y kiri (px) | y kanan (px) | Selisih absolut (px) |
|---|---:|---:|---:|
| [1] | [ ] | [ ] | [ ] |
| [2] | [ ] | [ ] | [ ] |
| [3] | [ ] | [ ] | [ ] |

## Disparity dan jarak
Lampirkan tangkapan disparity. Jelaskan cara memilih area valid, jarak subjek/objek dari kamera, dan acuan pengukuran jarak manual.

## Hasil pengukuran dan evaluasi
Isi satu baris untuk setiap pengulangan. Gunakan satuan cm.

| Label ukuran | Ulangan | Manual (cm) | Program (cm) | Galat absolut (cm) | Galat relatif (%) | Jarak Z (cm) |
|---|---:|---:|---:|---:|---:|---:|
| Tinggi subjek | 1 | [ ] | [ ] | [ ] | [ ] | [ ] |
| Tinggi subjek | 2 | [ ] | [ ] | [ ] | [ ] | [ ] |
| Tinggi subjek | 3 | [ ] | [ ] | [ ] | [ ] | [ ] |
| Panjang objek | 1 | [ ] | [ ] | [ ] | [ ] | [ ] |
| Lebar objek | 1 | [ ] | [ ] | [ ] | [ ] | [ ] |
| Tinggi objek | 1 | [ ] | [ ] | [ ] | [ ] | [ ] |

Galat absolut = |program − manual|. Galat relatif = 100 × galat absolut / manual. Ringkas rata-rata dan sebaran untuk tiap label ukuran.

## Pembahasan
Bahas pengaruh kalibrasi, tekstur, pencahayaan, sinkronisasi kamera, oklusi, pemilihan ujung titik, dan keterbatasan metode pengukuran manual berbantuan stereo.

## Kesimpulan
[Ringkas hasil berdasarkan data yang benar-benar diukur.]
