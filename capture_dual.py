"""Two-device capture. grab/retrieve reduces software delay, not hardware synchronization."""
import argparse
import csv
import time
from pathlib import Path
import cv2 as cv
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('--left',type=int,default=0); p.add_argument('--right',type=int,default=1)
p.add_argument('--width',type=int,default=640); p.add_argument('--height',type=int,default=480)
p.add_argument('--fps',type=float,default=30); p.add_argument('--session',default='data/sessions/lab01')
p.add_argument('--cols',type=int); p.add_argument('--rows',type=int)
a=p.parse_args()
if a.left==a.right: p.error('Indeks kiri dan kanan harus berbeda')
if a.fps<=0: p.error('FPS harus positif')
if bool(a.cols)!=bool(a.rows): p.error('Isi --cols dan --rows bersama')
folder=Path(a.session)
if folder.exists(): p.error('Folder sesi sudah ada; gunakan nama sesi baru')
folder.mkdir(parents=True)
for side in ('left','right'): (folder/side).mkdir()
cams=[]; writer=None; log=None; count=0; photos=0
print('S: simpan pasangan chessboard | R: mulai video | Q: selesai')
print('Tutup lensa kiri sebentar untuk mengecek label. grab/retrieve tidak menjamin sinkronisasi hardware.')
try:
    for index in (a.left,a.right):
        cam=cv.VideoCapture(index); cams.append(cam)
        if not cam.isOpened(): raise RuntimeError(f'Kamera {index} gagal dibuka; periksa indeks/koneksi/aplikasi lain')
        cam.set(cv.CAP_PROP_FRAME_WIDTH,a.width); cam.set(cv.CAP_PROP_FRAME_HEIGHT,a.height); cam.set(cv.CAP_PROP_FPS,a.fps)
    shape=None
    while True:
        g1=cams[0].grab(); t1=time.perf_counter(); g2=cams[1].grab(); t2=time.perf_counter()
        ok1,l=cams[0].retrieve(); ok2,r=cams[1].retrieve()
        if not(g1 and g2 and ok1 and ok2): raise RuntimeError('Salah satu kamera kehilangan frame')
        if l.shape!=r.shape: raise ValueError('Resolusi aktual kedua kamera berbeda; sesuaikan pengaturan')
        if shape is None: shape=l.shape; print('Resolusi aktual per kamera:',shape[1],shape[0])
        if l.shape!=shape: raise ValueError('Resolusi berubah saat merekam')
        pair=np.hstack((l,r)); preview=pair.copy(); w=l.shape[1]
        cv.putText(preview,'KIRI',(10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,0),2)
        cv.putText(preview,'KANAN',(w+10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,0),2)
        if writer:
            writer.write(pair); log.writerow([count,t1,t2]); count+=1
        cv.putText(preview,f'Photos {photos} | Video frames {count} | S photo R record Q quit',(10,55),cv.FONT_HERSHEY_SIMPLEX,.5,(0,0,255),1)
        cv.imshow('Dua kamera',preview); key=cv.waitKey(1)&255
        if key==ord('q'): break
        if key==ord('r') and writer is None:
            writer=cv.VideoWriter(str(folder/'stereo.avi'),cv.VideoWriter_fourcc(*'MJPG'),a.fps,(2*w,l.shape[0]))
            if not writer.isOpened(): raise RuntimeError('Gagal membuat video')
            log_file=open(folder/'frame_times.csv','w',newline=''); log=csv.writer(log_file)
            log.writerow(['frame','left_grab_return_s','right_grab_return_s'])
        if key==ord('s'):
            if a.cols:
                checks=[cv.findChessboardCornersSB(cv.cvtColor(v,cv.COLOR_BGR2GRAY),(a.cols,a.rows))[0] for v in (l,r)]
                if not all(checks): print('Pola belum terdeteksi pada kedua kamera; pasangan tidak disimpan'); continue
            name=f'{photos:04d}.png'
            saved=[cv.imwrite(str(folder/side/name),v) for side,v in (('left',l),('right',r))]
            if not all(saved): raise OSError('Gagal menyimpan pasangan gambar')
            photos+=1; print('Pasangan tersimpan:',name)
finally:
    for cam in cams: cam.release()
    if writer is not None: writer.release()
    if log is not None: log_file.close()
    cv.destroyAllWindows()
print('Folder:',folder,'Pasangan:',photos,'Frame video:',count)
print('Timestamp adalah waktu grab kembali di komputer, bukan waktu exposure kamera. FPS AVI nominal; evaluasi gerak memerlukan sinkronisasi perangkat.')
