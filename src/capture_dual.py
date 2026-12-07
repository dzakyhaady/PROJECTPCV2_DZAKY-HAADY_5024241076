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
p.add_argument('--backend',choices=['dshow','msmf','auto'],default='dshow')
a=p.parse_args()
if a.cols is not None and (a.cols<2 or a.rows is None or a.rows<2): p.error('Jumlah sudut dalam harus minimal 2 per arah')
if a.left==a.right: p.error('Indeks kiri dan kanan harus berbeda')
if a.fps<=0: p.error('FPS harus positif')
if bool(a.cols)!=bool(a.rows): p.error('Isi --cols dan --rows bersama')
folder=Path(a.session)
if folder.exists(): p.error('Folder sesi sudah ada; gunakan nama sesi baru')

cams=[]; overlay_writer=None; writer=None; log=None; count=0; photos=0
print('S: simpan pasangan chessboard | R: mulai video | Q: selesai')
print('Tutup lensa kiri sebentar untuk mengecek label. grab/retrieve tidak menjamin sinkronisasi hardware.')
if a.cols: print('Grid menunjukkan petak DALAM. Indikator blur/area/tepi hanya panduan heuristik, bukan jaminan akurasi. Variasikan pose.')
try:
    for index in (a.left,a.right):
        cam=cv.VideoCapture(index,{'dshow':cv.CAP_DSHOW,'msmf':cv.CAP_MSMF,'auto':cv.CAP_ANY}[a.backend]); cams.append(cam)
        if not cam.isOpened(): raise RuntimeError(f'Kamera {index} gagal dibuka; periksa indeks/koneksi/aplikasi lain')
        cam.set(cv.CAP_PROP_FRAME_WIDTH,a.width); cam.set(cv.CAP_PROP_FRAME_HEIGHT,a.height); cam.set(cv.CAP_PROP_FPS,a.fps)
    print('Pemanasan kamera; tunggu hingga kedua kamera mengirim gambar...')
    ready=[False,False]
    deadline=time.monotonic()+8
    while time.monotonic()<deadline and not all(ready):
        for i,cam in enumerate(cams):
            ok,frame=cam.read()
            ready[i]=ok and frame is not None
    if not all(ready):
        failed=[f'{side} (indeks {index})' for side,index,ok in zip(('KIRI','KANAN'),(a.left,a.right),ready) if not ok]
        raise RuntimeError('Tidak mendapat gambar dari '+', '.join(failed)+'. Uji indeks tersebut sendiri di menu 8; tutup aplikasi lain dan periksa USB.')
    folder.mkdir(parents=True)
    for side in ('left','right'): (folder/side).mkdir()
    shape=None
    failures=0
    while True:
        g1=cams[0].grab(); t1=time.perf_counter(); g2=cams[1].grab(); t2=time.perf_counter()
        ok1,l=cams[0].retrieve(); ok2,r=cams[1].retrieve()
        if not(g1 and g2 and ok1 and ok2):
            failures+=1
            if failures>=10:
                failed=[]
                if not(g1 and ok1): failed.append(f'KIRI indeks {a.left}')
                if not(g2 and ok2): failed.append(f'KANAN indeks {a.right}')
                raise RuntimeError('Frame gagal 10 kali: '+', '.join(failed)+'. Periksa sumber kamera dan koneksi USB.')
            continue
        failures=0
        if l.shape!=r.shape: raise ValueError('Resolusi aktual kedua kamera berbeda; sesuaikan pengaturan')
        if shape is None: shape=l.shape; print('Resolusi aktual per kamera:',shape[1],shape[0])
        if l.shape!=shape: raise ValueError('Resolusi berubah saat merekam')
        pair=np.hstack((l,r)); preview=pair.copy(); w=l.shape[1]
        cv.putText(preview,'KIRI',(10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,0),2)
        cv.putText(preview,'KANAN',(w+10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,0),2)
        checks=[]
        if a.cols:
            for i,image in enumerate((l,r)):
                detected,corners=cv.findChessboardCornersSB(cv.cvtColor(image,cv.COLOR_BGR2GRAY),(a.cols,a.rows))
                checks.append(detected)
                pane=preview[:,i*w:(i+1)*w]
                if detected:
                    cv.drawChessboardCorners(pane,(a.cols,a.rows),corners,True)
                    grid=corners.reshape(a.rows,a.cols,2)
                    # Only internal cells are bounded by detected inner corners.
                    for row in range(a.rows-1):
                        for col in range(a.cols-1):
                            polygon=np.array([grid[row,col],grid[row,col+1],grid[row+1,col+1],grid[row+1,col]],dtype=np.int32)
                            cv.polylines(pane,[polygon],True,(0,255,0),1,cv.LINE_AA)
                    pts=corners.reshape(-1,2)
                    hull=cv.convexHull(pts.astype(np.float32))
                    coverage=cv.contourArea(hull)/(image.shape[0]*image.shape[1])
                    bx,by,bw,bh=cv.boundingRect(pts.astype(np.float32))
                    crop=cv.cvtColor(image[by:by+bh,bx:bx+bw],cv.COLOR_BGR2GRAY)
                    sharp=float(cv.Laplacian(crop,cv.CV_64F).var()) if crop.size else 0.
                    margin=min(float(pts[:,0].min()),float(pts[:,1].min()),image.shape[1]-1-float(pts[:,0].max()),image.shape[0]-1-float(pts[:,1].max()))
                    warnings=[]
                    if coverage<.025: warnings.append('PAPAN KECIL')
                    if coverage>.65: warnings.append('TERLALU DEKAT')
                    if margin<20: warnings.append('DEKAT TEPI')
                    if sharp<60: warnings.append('CEK BLUR')
                    message=' / '.join(warnings) if warnings else 'POSE TERBACA - tahan diam'
                    cv.putText(preview,message,(i*w+10,135),cv.FONT_HERSHEY_SIMPLEX,.45,(0,255,255) if warnings else (0,255,0),1)
                    cv.putText(preview,f'Area sudut {coverage:.0%} | Sharp {sharp:.0f} | Margin {margin:.0f}px',(i*w+10,155),cv.FONT_HERSHEY_SIMPLEX,.4,(0,255,255),1)

                label=('OK' if detected else 'TIDAK TERDETEKSI')
                cv.putText(preview,f'{label}: {a.cols}x{a.rows}',(i*w+10,85),cv.FONT_HERSHEY_SIMPLEX,.5,(0,255,0) if detected else (0,0,255),2)
            cv.putText(preview,'SIAP SIMPAN (S)' if all(checks) else 'Tahan papan diam, pola harus lengkap di kedua kamera',(10,110),cv.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1)

        if writer:
            writer.write(pair); log.writerow([count,t1,t2]); count+=1
        cv.putText(preview,f'Photos {photos} | Video frames {count} | S photo R record Q quit',(10,55),cv.FONT_HERSHEY_SIMPLEX,.5,(0,0,255),1)
        if overlay_writer is not None: overlay_writer.write(preview)
        cv.imshow('Dua kamera',preview); key=cv.waitKey(1)&255
        if key==ord('q') or cv.getWindowProperty('Dua kamera',cv.WND_PROP_VISIBLE)<1: break
        if key==ord('r') and writer is None:
            writer=cv.VideoWriter(str(folder/'stereo.avi'),cv.VideoWriter_fourcc(*'MJPG'),a.fps,(2*w,l.shape[0]))
            if not writer.isOpened(): raise RuntimeError('Gagal membuat video')
            if a.cols:
                overlay_writer=cv.VideoWriter(str(folder/'chessboard_tracking.avi'),cv.VideoWriter_fourcc(*'MJPG'),a.fps,(2*w,l.shape[0]))
                if not overlay_writer.isOpened(): raise RuntimeError('Gagal membuat video indikator chessboard')
            log_file=open(folder/'frame_times.csv','w',newline=''); log=csv.writer(log_file)
            log.writerow(['frame','left_grab_return_s','right_grab_return_s'])
        if key==ord('s'):
            if a.cols:
                if not all(checks): print('Pola belum terdeteksi pada kedua kamera; pasangan tidak disimpan'); continue
            name=f'{photos:04d}.png'
            saved=[cv.imwrite(str(folder/side/name),v) for side,v in (('left',l),('right',r))]
            if not all(saved): raise OSError('Gagal menyimpan pasangan gambar')
            if a.cols:
                evidence=folder/'preview'; evidence.mkdir(exist_ok=True)
                cv.imwrite(str(evidence/name),preview)
            photos+=1; print('Pasangan tersimpan:',name)
finally:
    for cam in cams: cam.release()
    if writer is not None: writer.release()
    if overlay_writer is not None: overlay_writer.release()
    if log is not None: log_file.close()
    cv.destroyAllWindows()
print('Folder:',folder,'Pasangan:',photos,'Frame video:',count)
print('Timestamp adalah waktu grab kembali di komputer, bukan waktu exposure kamera. FPS AVI nominal; evaluasi gerak memerlukan sinkronisasi perangkat.')
