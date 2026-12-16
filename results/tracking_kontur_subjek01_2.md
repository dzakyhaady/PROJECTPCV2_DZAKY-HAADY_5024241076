# Pemeriksaan versi kontur stereo

Acuan tampilan: depan_output.mp4 milik teman pengguna. Tampilan yang diamati: kontur hijau, garis ukur kuning, label tinggi/jarak, dan inset disparity. Acuan tidak menyediakan kode atau bukti metode pengukuran sehingga implementasi tidak diasumsikan identik.

Implementasi `src/contour_height.py` memakai kalibrasi lama yang tersedia, OpenCV/NumPy, segmentasi lapisan depth stereo di tengah gambar, dan pemilihan kontur otomatis. Tidak ada input kotak manual.

Pengujian pada subjek01_2 memproses 1.008 frame dan menghasilkan MP4 yang terbaca kembali sebanyak 1.008 frame. Folder: `outputs/contour_20261217_021614_179971/`.

- ESTIMATE: 154 frame.
- CLIPPED: 642 frame.
- NO_PERSON: 212 frame.
- Frame 476: estimasi mentah 183,58 cm, median berjalan 183,34 cm, Z 356,81 cm.
- Rentang estimasi mentah seluruh frame yang diberi ESTIMATE: 63,45–196,39 cm; median 162,05 cm.

Rentang hasil dan banyaknya frame ditolak menunjukkan metode masih belum andal sebagai evaluasi tinggi badan sepanjang video. ESTIMATE hanya berarti persyaratan heuristik tersedia, bukan bahwa orang dan ujung tubuh sudah benar. Kontur bisa memasukkan latar pada kedalaman mirip atau kehilangan anggota tubuh. Angka pada frame 476 bukan bukti akurasi keseluruhan dan tidak boleh dijadikan pengganti evaluasi manual. Pada komputer ini contoh frame 476 diproses sekitar 5,9 FPS sehingga pemutaran dengan pemrosesan langsung belum mencapai 30 FPS input; MP4 ekspor mengikuti FPS asli. Hasil lebih tepat disebut overlay otomatis pada rekaman, bukan jaminan pengukuran real time 30 FPS.

Menu 10 di `main.py` menjalankan versi kontur. Skrip HOG sebelumnya tetap tersedia sebagai eksperimen terpisah. Versi kontur saat ini menampilkan pengukuran tubuh; fitur pengukuran objek magenta pada video referensi tidak ditambahkan dalam perubahan ini.
