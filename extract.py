import argparse
from pathlib import Path
import cv2 as cv

p = argparse.ArgumentParser(description='Ekstrak pasangan frame kiri/kanan dari video SBS')
p.add_argument('video', help='Video stereo side-by-side; kamera kiri harus di sisi kiri')
p.add_argument('--every', type=int, default=20, help='Ambil satu frame setiap N frame')
p.add_argument('--out-dir', default='data/calibration', help='Folder keluaran')
a = p.parse_args()
if a.every < 1:
    p.error('--every harus lebih besar dari 0')

out = Path(a.out_dir)
for side in ('left', 'right'):
    (out / side).mkdir(parents=True, exist_ok=True)

capture = cv.VideoCapture(a.video)
if not capture.isOpened():
    raise ValueError(f'Video tidak dapat dibuka: {a.video}')

frame_index = 0
saved = 0
while True:
    ok, frame = capture.read()
    if not ok:
        break
    if frame.shape[1] % 2:
        capture.release()
        raise ValueError('Video SBS harus memiliki lebar genap')
    if frame_index % a.every == 0:
        width = frame.shape[1] // 2
        left_path = out / 'left' / f'{frame_index:06d}.png'
        right_path = out / 'right' / f'{frame_index:06d}.png'
        left_ok = cv.imwrite(str(left_path), frame[:, :width])
        right_ok = cv.imwrite(str(right_path), frame[:, width:])
        if not (left_ok and right_ok):
            capture.release()
            raise OSError('Gagal menyimpan pasangan frame; periksa ruang dan izin folder')
        saved += 1
    frame_index += 1
capture.release()
if saved == 0:
    raise ValueError('Tidak ada frame yang berhasil diekstrak')
print(f'Frame video: {frame_index}; pasangan tersimpan: {saved}; folder: {out.resolve()}')
