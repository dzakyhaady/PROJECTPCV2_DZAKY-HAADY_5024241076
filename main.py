"""Satu pintu masuk proyek stereo dua kamera."""
from pathlib import Path
import subprocess
import sys
from datetime import datetime
ROOT=Path(__file__).resolve().parent

def ask(label, default=None):
    suffix=f' [{default}]' if default is not None else ''
    while True:
        value=input(label+suffix+': ').strip()
        if value: return value
        if default is not None: return default
        print('Isi sesuai data yang benar.')

def run(script,*args):
    result=subprocess.run([sys.executable,str(ROOT/script),*args],cwd=ROOT)
    if result.returncode: print('Tahap gagal; baca pesan di atas sebelum melanjutkan.')

def capture(default, chessboard=False):
    print('Masukkan dua indeks BERBEDA yang sudah dikenali. Enter memakai angka dalam kurung.')
    while True:
        left=ask('Indeks kamera fisik KIRI','0')
        right=ask('Indeks kamera fisik KANAN','1')
        if not left.isdecimal() or not right.isdecimal():
            print('Indeks harus angka 0, 1, 2, dan seterusnya.'); continue
        if int(left)==int(right):
            print('Kiri dan kanan tidak boleh sama. Silakan isi ulang.'); continue
        break
    candidate=default
    counter=2
    while (ROOT/candidate).exists():
        candidate=default+'_'+str(counter); counter+=1
    while True:
        session=ask('Folder sesi BARU (Enter untuk nama yang tersedia)',candidate)
        if (ROOT/session).exists():
            print('Folder sudah ada. Pilih nama lain agar data sebelumnya aman.'); continue
        break
    print('Klik jendela kamera: S simpan chessboard, R mulai video, Q selesai.')
    print('Huruf R digunakan di JENDELA KAMERA, bukan di menu terminal.')
    extra=[]
    if chessboard:
        print('Hitung pola pada papan BARU; jangan menebak dari file lama.')
        cols=ask('Jumlah sudut DALAM kolom')
        rows=ask('Jumlah sudut DALAM baris')
        extra=['--cols',cols,'--rows',rows]
    run('src/capture_dual.py','--left',left,'--right',right,'--session',session,*extra)
    print('Folder sesi yang dipilih:',session)

while True:
    print('\nPCV 2 - Dzaky Haady / 5024241076')
    print('10 Tracking tubuh + kotak otomatis: kontur, ukuran, dan disparity')
    print('9 DEMO tracking: satu webcam atau dua kamera')
    print('8 LATIHAN SEKARANG: buka kamera laptop langsung (R rekam, Q selesai)')
    print('Ketik angka menu lalu tekan Enter. Kamera baru terbuka setelah menu dipilih.')
    print('1 Buka dua kamera dan ambil chessboard (S simpan, Q selesai)\n2 Kalibrasi gambar chessboard\n3 Rekam subjek (R mulai, Q selesai)\n4 Ukur video\n5 Evaluasi hasil\n6 Alat tambahan: satu perangkat SBS / ekstraksi video\n0 Keluar')
    choice=input('Pilihan: ').strip()
    if choice=='0': break
    if choice=='10':
        run('src/contour_height.py',ask('Video stereo','data/sessions/subjek01_2/stereo.avi'),
            '--start-frame',ask('Mulai dari frame','0'))
        continue
    if choice=='9':
        mode=ask('Demo: 1 = webcam laptop, 2 = stereo','1')
        if mode=='1':
            run('src/demo_webcam.py','--camera',ask('Indeks webcam','0'),'--backend',ask('Metode: dshow / msmf / auto','dshow'))
        elif mode=='2':
            if not (ROOT/'calibration.npz').exists():
                print('Kalibrasi belum tersedia; jalankan menu 2.'); continue
            run('src/demo_tracking.py','--left',ask('Indeks kamera sama seperti kalibrasi: KIRI'),'--right',ask('Indeks kamera sama seperti kalibrasi: KANAN'))
        else: print('Pilih 1 atau 2.')
    elif choice=='8':
        filename='data/videos/latihan_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.avi'
        print('Tutup Camera Windows terlebih dahulu. Jika hitam, tekan Q lalu coba indeks berikutnya.')
        print('Nomor kamera bergantung pada laptop; kamera virtual juga bisa memiliki nomor.')
        camera=ask('Indeks kamera yang akan dicoba','0')
        backend=ask('Metode pembukaan: msmf / dshow / auto','msmf')
        run('tools/record_stereo.py','--webcam','--camera',camera,'--backend',backend,'--out',filename)
    elif choice=='1': capture('data/sessions/papan01',chessboard=True)
    elif choice=='2':
        session=ask('Folder sesi chessboard','data/sessions/papan01')
        cols=ask('Sudut DALAM kolom'); rows=ask('Sudut DALAM baris'); square=ask('Sisi kotak yang DIUKUR (cm)')
        run('src/calibrate.py','--left',str(Path(session)/'left'),'--right',str(Path(session)/'right'),'--cols',cols,'--rows',rows,'--square-cm',square)
    elif choice=='3': capture('data/sessions/subjek01')
    elif choice=='4':
        if not (ROOT/'calibration.npz').exists():
            print('Belum ada calibration.npz. Jalankan menu 2 hingga berhasil terlebih dahulu.')
            print('Pilih folder sesi yang berisi gambar left/right, bukan folder sesi kosong.')
            continue
        run('src/measure.py',ask('Video subjek','data/sessions/subjek01/stereo.avi'))
    elif choice=='5': run('src/evaluate.py',ask('CSV evaluasi','data/evaluation.csv'))
    elif choice=='6':
        tool=ask('1 Rekam satu perangkat SBS, 2 Ekstrak video SBS','1')
        if tool=='1': run('tools/record_stereo.py','--camera',ask('Indeks perangkat','0'),'--out',ask('Nama video BARU','data/videos/latihan.avi'))
        elif tool=='2': run('tools/extract.py',ask('Video SBS'),'--out-dir',ask('Folder pasangan keluaran','data/calibration'),'--every',ask('Interval frame','30'))
        else: print('Pilihan tidak tersedia.')
    else: print('Pilih angka yang tersedia.')



