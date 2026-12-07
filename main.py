"""Satu pintu masuk proyek stereo dua kamera."""
from pathlib import Path
import subprocess
import sys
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

def capture(default):
    run('src/capture_dual.py','--left',ask('Indeks kamera kiri','0'),'--right',ask('Indeks kamera kanan','1'),'--session',ask('Folder sesi BARU',default))

while True:
    print('\nPCV 2 - Dzaky Haady / 5024241076')
    print('1 Buka dua kamera dan ambil chessboard (S simpan, Q selesai)\n2 Kalibrasi gambar chessboard\n3 Rekam subjek (R mulai, Q selesai)\n4 Ukur video\n5 Evaluasi hasil\n6 Alat tambahan: satu perangkat SBS / ekstraksi video\n0 Keluar')
    choice=input('Pilihan: ').strip()
    if choice=='0': break
    if choice=='1': capture('data/sessions/papan01')
    elif choice=='2':
        session=ask('Folder sesi chessboard','data/sessions/papan01')
        cols=ask('Sudut DALAM kolom'); rows=ask('Sudut DALAM baris'); square=ask('Sisi kotak yang DIUKUR (cm)')
        run('src/calibrate.py','--left',str(Path(session)/'left'),'--right',str(Path(session)/'right'),'--cols',cols,'--rows',rows,'--square-cm',square)
    elif choice=='3': capture('data/sessions/subjek01')
    elif choice=='4': run('src/measure.py',ask('Video subjek','data/sessions/subjek01/stereo.avi'))
    elif choice=='5': run('src/evaluate.py',ask('CSV evaluasi','data/evaluation.csv'))
    elif choice=='6':
        tool=ask('1 Rekam satu perangkat SBS, 2 Ekstrak video SBS','1')
        if tool=='1': run('tools/record_stereo.py','--camera',ask('Indeks perangkat','0'),'--out',ask('Nama video BARU','data/videos/latihan.avi'))
        elif tool=='2': run('tools/extract.py',ask('Video SBS'),'--out-dir',ask('Folder pasangan keluaran','data/calibration'),'--every',ask('Interval frame','30'))
        else: print('Pilihan tidak tersedia.')
    else: print('Pilih angka yang tersedia.')
