# Tracking tubuh dan objek otomatis

Jalankan dari folder proyek:

```powershell
.\.venv\Scripts\python.exe src/contour_height.py
```

Menu 10 di `.\.venv\Scripts\python.exe main.py` menjalankan program yang sama. SPASI menjeda, Q/ESC keluar. `--headless` mengekspor tanpa jendela, `--start-frame 476` memulai dari bagian tertentu, `--max-frames N` membatasi jumlah frame. Program memakai video `data/sessions/subjek01_2/stereo.avi` dan kalibrasi lama `calibration.npz` secara default.

## Perubahan versi ini

- Segmentasi manusia memakai PPHumanSeg lewat OpenCV DNN. Bobot dan lisensinya tersedia di `models/`; sumber/model dijelaskan di `models/README.md`. Pemrosesan hanya memakai OpenCV dan NumPy, tanpa PyTorch/Ultralytics/ONNX Runtime.
- Tinggi dihitung sebagai jarak Euclidean dua titik 3D pada kepala dan telapak kaki dengan depth lokal masing-masing, bukan mengalikan seluruh tinggi piksel dengan satu depth torso.
- Kontur tubuh ditampilkan hijau; titik kepala/kaki dan garis tinggi ditampilkan ketika pengukuran lengkap tersedia.
- Objek merah/kuning di sekitar tangan/torso dicari dari warna, bentuk, dan area relatif terhadap subjek; kandidat digambar magenta. Kedalaman stereo memberi estimasi sisi pendek dan panjang permukaan yang terlihat. Ini khusus objek berwarna yang dipegang pada rekaman ini, bukan detektor semua jenis benda.
- Tinggi tampil memakai median hingga 60 pengukuran valid terakhir. Saat tubuh terpotong atau depth gagal, label **Terakhir valid ... @ frame ...** menyatakan hasil terdahulu, bukan pengukuran baru pada frame sekarang. CSV memisahkan hasil frame sekarang dan hasil terakhir.

## Keluaran

Folder baru `outputs/contour_<waktu>/` berisi `tracking.mp4`, `height.csv`, `summary.txt`, `calibration_used.npz`, dan contoh gambar jika ada pengukuran valid. CSV berisi status tubuh, tinggi mentah, median, Z kepala/kaki, status objek, ukuran sisi objek, serta nomor frame hasil valid terakhir.

Ukuran manual badan **179 cm** disimpan pada `data/ukuran_manual.json` untuk evaluasi. Program pengukuran tidak membaca atau memakainya untuk menyesuaikan hasil. Hasil laporan sebelumnya yang memakai 178 cm adalah catatan historis; evaluasi baru harus memakai 179 cm sesuai koreksi pengguna.

## Keterbatasan rekaman dan metode

Inspeksi frame 218, 500, dan 700 menunjukkan telapak kaki menyentuh/keluar batas bawah gambar. Pada bagian awal tubuh juga terpotong. Kalibrasi tidak dapat memulihkan ujung tubuh yang tidak terekam. Status CLIPPED akan tetap muncul pada frame tersebut; kontur tubuh dan objek dapat tetap ditampilkan, dan nilai tinggi valid terakhir ditandai sebagai hasil terdahulu.

PPHumanSeg merupakan segmentasi semantik, sehingga manusia yang bersentuhan di gambar bisa menyatu. Kandidat dipilih dari ukuran dan posisi di tengah, dengan filter rentang depth adegan; ini bukan pengenalan identitas. Banyaknya piksel disparity valid dan pemisahan depth kepala/kaki diperiksa sebelum menghitung ukuran.

Tinggi mengasumsikan tubuh berdiri tegak dengan ujung kepala/kaki terlihat. Rambut, pose, blur, resolusi mask, galat disparity, dan sinkronisasi kamera memengaruhi hasil. Pemilihan depth di sekitar titik ujung masih merupakan pendekatan. Median mengurangi fluktuasi, tetapi tidak menghilangkan bias.

Ukuran objek adalah dimensi bidang muka terlihat dengan pendekatan bidang sejajar kamera; rotasi keluar bidang, tepi tertutup tangan, dan perbedaan depth dapat menimbulkan galat. Ketebalan objek yang tidak terlihat tidak diukur. Jangan menganggap ukuran objek benar hanya karena kotak magenta terdeteksi. Tinjau overlay dan bandingkan dengan ukuran manual 17 × 23,6 cm yang tercatat sebelumnya.

FPS pemrosesan ditampilkan; komputer ini belum selalu mencapai 30 FPS input. Video ekspor mempertahankan durasi/FPS nominal rekaman. Contoh video teman menjadi acuan tampilan saja, bukan sumber angka atau hasil pengukuran.
