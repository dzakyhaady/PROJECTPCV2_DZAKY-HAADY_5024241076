"""Record one side-by-side stereo camera without resizing its frames."""
import argparse
import time
from pathlib import Path
import cv2 as cv
p=argparse.ArgumentParser()
p.add_argument('--camera',type=int,default=0)
p.add_argument('--width',type=int,default=1280)
p.add_argument('--height',type=int,default=480)
p.add_argument('--fps',type=float,default=30)
p.add_argument('--out',required=True)
p.add_argument('--webcam',action='store_true',help='Latihan kamera tunggal, bukan pengukuran stereo')
p.add_argument('--preview-seconds',type=float,default=0,help='Tutup preview otomatis setelah N detik, tanpa merekam otomatis')
p.add_argument('--backend',choices=['auto','dshow','msmf'],default='dshow')
a=p.parse_args()
path=Path(a.out)
if path.exists(): p.error('File sudah ada; pilih nama baru agar rekaman tidak tertimpa')
path.parent.mkdir(parents=True,exist_ok=True)
backend={'auto':cv.CAP_ANY,'dshow':cv.CAP_DSHOW,'msmf':cv.CAP_MSMF}[a.backend]
c=cv.VideoCapture(a.camera,backend)
if not c.isOpened(): raise RuntimeError('Kamera tidak dapat dibuka. Tutup aplikasi kamera lain lalu coba indeks atau --backend auto.')
if not a.webcam:
    c.set(cv.CAP_PROP_FRAME_WIDTH,a.width); c.set(cv.CAP_PROP_FRAME_HEIGHT,a.height); c.set(cv.CAP_PROP_FPS,a.fps)
writer=None; count=0
print('LATIHAN WEBCAM: R mulai merekam, Q selesai. Tidak untuk pengukuran stereo.' if a.webcam else 'STEREO SBS: pastikan kiri-kanan berdampingan. R rekam, Q selesai.')
print('Perangkat:',a.camera,'Backend:',c.getBackendName())
started=time.monotonic()
try:
    while True:
        ok,frame=c.read()
        if not ok: raise RuntimeError('Kamera tidak terbaca. Periksa indeks kamera dan aplikasi lain yang memakai kamera.')
        h,w=frame.shape[:2]
        if writer is not None:
            writer.write(frame); count+=1
        preview=frame.copy()
        if float(frame.mean())<2:
            cv.putText(preview,'SUMBER GELAP: coba indeks / backend lain (Q keluar)',(10,70),cv.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1)
        cv.putText(preview,f'{w}x{h} | '+('REC' if writer else 'PREVIEW: R record, Q quit'),(15,30),cv.FONT_HERSHEY_SIMPLEX,.7,(0,0,255),2)
        cv.imshow('Stereo capture',preview)
        key=cv.waitKey(1)&255
        if cv.getWindowProperty('Stereo capture',cv.WND_PROP_VISIBLE)<1: break
        if a.preview_seconds>0 and time.monotonic()-started>=a.preview_seconds: break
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
print('Frame tersimpan:',count,'di',path) if count else print('Preview selesai. Belum merekam karena R belum ditekan; tidak ada video yang disimpan.')



