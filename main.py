"""Menu proyek; semua perintah memakai interpreter Python yang sama."""
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parent

def ask(label,default):
    return input(f'{label} [{default}]: ').strip() or default

def run(script,*args):
    result=subprocess.run([sys.executable,str(ROOT/script),*args],cwd=ROOT)
    if result.returncode: print('Tahap gagal. Baca pesan di atas sebelum melanjutkan.')

while True:
    print('\nPCV 2 — Dzaky Haady / 5024241076')
    print('1 Rekam chessboard / latihan kamera\n2 Ekstrak gambar chessboard\n3 Kalibrasi sendiri\n4 Rekam subjek\n5 Ukur video\n6 Evaluasi hasil\n7 Buka DUA perangkat kamera / simpan chessboard / rekam video\n0 Keluar')
    choice=input('Pilihan: ').strip()
    if choice=='0': break
    if choice in ('1','4'):
        default='chessboard_sbs.avi' if choice=='1' else 'subject_sbs.avi'
        run('record_stereo.py','--camera',ask('Indeks kamera','0'),'--out',ask('Video keluaran','data/videos/'+default))
    elif choice=='7':
        run('capture_dual.py','--left',ask('Indeks kamera kiri','0'),'--right',ask('Indeks kamera kanan','1'),'--session',ask('Folder sesi BARU','data/sessions/lab01'))
    elif choice=='2':
        run('extract.py',ask('Video chessboard','data/videos/chessboard_sbs.avi'),'--every',ask('Interval frame','30'))
    elif choice=='3':
        run('calibrate.py','--cols',ask('Jumlah sudut DALAM kolom','9'),'--rows',ask('Jumlah sudut DALAM baris','6'),'--square-cm',ask('Sisi kotak nyata (cm); WAJIB ukur','2.5'))
    elif choice=='5':
        run('measure.py',ask('Video subjek','data/videos/subject_sbs.avi'))
    elif choice=='6': run('evaluate.py',ask('CSV evaluasi','data/evaluation.csv'))
    else: print('Pilih angka yang tersedia.')

