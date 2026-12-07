"""Single-webcam tracking exercise; pixel units only, no calibration needed."""
import argparse
import time
import cv2 as cv
p=argparse.ArgumentParser()
p.add_argument('--camera',type=int,default=0)
p.add_argument('--backend',choices=['auto','dshow','msmf'],default='dshow')
a=p.parse_args()
c=cv.VideoCapture(a.camera,{'auto':cv.CAP_ANY,'dshow':cv.CAP_DSHOW,'msmf':cv.CAP_MSMF}[a.backend])
if not c.isOpened():
    c.release()
    raise RuntimeError('Kamera tidak terbuka. Tutup Camera Windows lalu pilih indeks/backend lain.')
name='Demo 1 kamera - tracking pixel'
template=None; box=None; failures=0; last_shape=None
print('S: drag target lalu ENTER | C: hapus target | Q/ESC: selesai')
print('Tracking template berukuran tetap. Tidak menghitung cm atau jarak. Gerakkan perlahan ke samping.')
started=time.monotonic()
try:
    while True:
        ok,frame=c.read()
        if not ok or frame is None:
            failures+=1
            if failures>=30: raise RuntimeError('Kamera tidak mengirim gambar. Coba indeks/backend lain.')
            continue
        failures=0
        if last_shape is not None and frame.shape!=last_shape: template=None; box=None
        last_shape=frame.shape
        gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY); view=frame.copy()
        if template is not None:
            x,y,w,h=box; pad=90
            x0=max(0,x-pad); y0=max(0,y-pad)
            search=gray[y0:min(gray.shape[0],y+h+pad),x0:min(gray.shape[1],x+w+pad)]
            response=cv.matchTemplate(search,template,cv.TM_CCOEFF_NORMED)
            _,score,_,pos=cv.minMaxLoc(response)
            if score>=.65:
                x=x0+pos[0]; y=y0+pos[1]; box=(x,y,w,h)
                cv.rectangle(view,(x,y),(x+w,y+h),(0,255,0),2)
                cv.putText(view,f'TRACKING | {w} x {h} px | score {score:.2f}',(10,65),cv.FONT_HERSHEY_SIMPLEX,.55,(0,255,0),2)
            else:
                template=None; box=None
                print('Target hilang atau berubah bentuk. Tekan S untuk pilih ulang.')
        if template is None:
            cv.putText(view,'Belum ada target / hilang: tekan S',(10,65),cv.FONT_HERSHEY_SIMPLEX,.55,(0,255,255),2)
        cv.putText(view,'S pilih target | C reset | Q keluar',(10,25),cv.FONT_HERSHEY_SIMPLEX,.55,(0,255,255),2)
        cv.putText(view,'LATIHAN: piksel saja, tanpa ukuran cm / depth',(10,45),cv.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1)
        if float(gray.mean())<2 and time.monotonic()-started>2:
            cv.putText(view,'Sumber gelap: cek indeks / kamera virtual',(10,90),cv.FONT_HERSHEY_SIMPLEX,.5,(0,0,255),2)
        cv.imshow(name,view); key=cv.waitKey(1)&255
        if key in (ord('q'),27) or cv.getWindowProperty(name,cv.WND_PROP_VISIBLE)<1: break
        if key==ord('c'): template=None; box=None
        if key==ord('s'):
            x,y,w,h=map(int,cv.selectROI('Drag target lalu ENTER',frame,False,False))
            cv.destroyWindow('Drag target lalu ENTER')
            if w>=10 and h>=10 and float(gray[y:y+h,x:x+w].std())>3:
                box=(x,y,w,h); template=gray[y:y+h,x:x+w].copy()
            else: print('Pemilihan batal atau target terlalu kecil/polos.')
finally:
    c.release(); cv.destroyAllWindows()
