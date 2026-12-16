# Model segmentasi manusia

Model: PPHumanSeg FP32, `human_segmentation_pphumanseg_2023mar.onnx`.
Sumber: https://github.com/opencv/opencv_zoo/tree/main/models/human_segmentation_pphumanseg
Unduhan: https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/human_segmentation_pphumanseg/human_segmentation_pphumanseg_2023mar.onnx
SHA256: 552d8a984054e59b5d773d24b9b12022b22046ceb2bbc4c9aaeaceb36a9ddf24
Lisensi: Apache 2.0, salinan tersedia pada LICENSE-PPHumanSeg.txt.

Model dijalankan memakai `cv.dnn` dari OpenCV, dengan NumPy untuk pemrosesan output. Tidak memerlukan PyTorch, TensorFlow, Ultralytics, atau ONNX Runtime. Bobot pralatih adalah data model tambahan; jelaskan penggunaannya dalam laporan. Model membedakan manusia dan latar secara semantik, bukan pengenalan identitas atau segmentasi instance.

File ONNX disertakan dalam folder ini agar program dapat berjalan tanpa unduhan saat memproses video. Preprocessing mengikuti spesifikasi OpenCV Zoo: RGB 192x192, nilai dinormalisasi ke rentang -1 sampai 1. Jangan mengubah bobot atau skala hasil menggunakan tinggi manual pengguna.
