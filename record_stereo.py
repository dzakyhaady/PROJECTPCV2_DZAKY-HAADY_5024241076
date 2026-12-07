"""Record one side-by-side stereo camera without resizing its frames."""
import argparse
from pathlib import Path
import cv2 as cv
p=argparse.ArgumentParser()
p.add_argument('--camera',type=int,default=0)
p.add_argument('--width',type=int,default=1280)
p.add_argument('--height',type=int,default=480)
p.add_argument('--fps',type=float,default=30)
p.add_argument('--out',required=True)
a=p.parse_args()
path=Path(a.out)
if path.exists(): p.error('File sudah ada; pilih nama baru agar rekaman tidak tertimpa')
path.parent.mkdir(parents=True,exist_ok=True)
c=cv.VideoCapture(a.camera)
c.set(cv.CAP_PROP_FRAME_WIDTH,a.width); c.set(cv.CAP_PROP_FRAME_HEIGHT,a.height); c.set(cv.CAP_PROP_FPS,a.fps)
writer=None; count=0
print('Periksa bahwa tampilan berisi KIRI dan KANAN. R mulai merekam; Q selesai. Jangan gunakan webcam tunggal.')
try:
    while True:
        ok,frame=c.read()
        if not ok: raise RuntimeError('Kamera tidak terbaca. Periksa indeks kamera dan aplikasi lain yang memakai kamera.')
        h,w=frame.shape[:2]
        if writer is not None:
            writer.write(frame); count+=1
        preview=frame.copy()
        cv.putText(preview,f'{w}x{h} | '+('REC' if writer else 'PREVIEW: R record, Q quit'),(15,30),cv.FONT_HERSHEY_SIMPLEX,.7,(0,0,255),2)
        cv.imshow('Stereo capture',preview)
        key=cv.waitKey(1)&255
        if key==ord('q'): break
        if key==ord('r') and writer is None:
            if w%2: raise ValueError('Lebar SBS harus genap')
            actual_fps=c.get(cv.CAP_PROP_FPS)
            if actual_fps<=0: actual_fps=a.fps
            writer=cv.VideoWriter(str(path),cv.VideoWriter_fourcc(*'MJPG'),actual_fps,(w,h))
            if not writer.isOpened(): raise RuntimeError('Perekam gagal dibuka; gunakan ekstensi .avi')
            print('Resolusi tersimpan:',w,h,'FPS metadata:',actual_fps)
finally:
    c.release()
    if writer is not None: writer.release()
    cv.destroyAllWindows()
print('Frame tersimpan:',count,'di',path)
