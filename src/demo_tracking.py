"""Live ROI template tracking demo; manual initialization, not person detection."""
import argparse
import csv
import time
from pathlib import Path
from datetime import datetime
import cv2 as cv
import numpy as np
from calibration_io import load_calibration
p=argparse.ArgumentParser()
p.add_argument('--left',type=int,required=True); p.add_argument('--right',type=int,required=True)
p.add_argument('--calibration',default='calibration.npz')
p.add_argument('--fps',type=float,default=15,help='FPS nominal file, kecepatan aktual dicatat CSV')
a=p.parse_args()
if a.fps<=0: p.error('FPS harus positif')
if a.left==a.right: p.error('Indeks harus berbeda')
z=load_calibration(a.calibration); size=tuple(map(int,z['size']))
maps=[cv.initUndistortRectifyMap(z[f'K{i}'],z[f'D{i}'],z[f'R{i}'],z[f'P{i}'],size,cv.CV_32FC1) for i in (1,2)]
minimum=-128 if z['Q'][3,2]<0 else 0
matcher=cv.StereoSGBM_create(minDisparity=minimum,numDisparities=128,blockSize=5,P1=200,P2=800,uniquenessRatio=10,speckleWindowSize=100,speckleRange=2)
cams=[]; template=None; box=None
raw_writer=None; overlay_writer=None; csv_file=None; csv_writer=None; recording=False
record_count=0; frame_index=0; last_time=time.monotonic(); folder=None
print('S: pilih target drag lalu ENTER | R: mulai/stop rekaman | Q: selesai. Depth memerlukan dua kamera.')
print('Gerakkan target perlahan. Jika hilang, pilih ulang dengan S. Ukuran hanya estimasi bidang menghadap kamera.')
try:
    for index in (a.left,a.right):
        cam=cv.VideoCapture(index,cv.CAP_DSHOW); cams.append(cam)
        cam.set(cv.CAP_PROP_FRAME_WIDTH,size[0]); cam.set(cv.CAP_PROP_FRAME_HEIGHT,size[1])
        if not cam.isOpened(): raise RuntimeError(f'Kamera {index} gagal dibuka')
    fail=0
    while True:
        capture_time=time.monotonic()
        status='NO_TARGET'; depth=width=height=score=None; fraction=None
        g=[cam.grab() for cam in cams]
        frames=[cam.retrieve() for cam in cams]
        if not all(g) or not all(ok and im is not None for ok,im in frames):
            fail+=1
            if fail>30: raise RuntimeError('Kamera tidak mengirim pasangan gambar; periksa indeks dan aplikasi lain')
            continue
        fail=0
        if any((im.shape[1],im.shape[0])!=size for _,im in frames): raise ValueError('Resolusi aktual berbeda dari kalibrasi')
        l,r=[cv.remap(frames[i][1],*maps[i],cv.INTER_LINEAR) for i in range(2)]
        gray=cv.cvtColor(l,cv.COLOR_BGR2GRAY); view=l.copy()
        cv.putText(view,'S pilih target | R rekam/stop | Q keluar',(10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),2)
        if template is not None:
            x,y,w,h=box; pad=70
            x0=max(0,x-pad); y0=max(0,y-pad); x1=min(size[0],x+w+pad); y1=min(size[1],y+h+pad)
            search=gray[y0:y1,x0:x1]
            response=cv.matchTemplate(search,template,cv.TM_CCOEFF_NORMED)
            _,score,_,pos=cv.minMaxLoc(response)
            if score<.65:
                cv.putText(view,'TARGET HILANG - tekan S pilih ulang',(10,55),cv.FONT_HERSHEY_SIMPLEX,.55,(0,0,255),2)
                template=None; box=None
                status='LOST'
            else:
                x=x0+pos[0]; y=y0+pos[1]; box=(x,y,w,h)
                status='TRACKED_NO_DEPTH'
                cv.rectangle(view,(x,y),(x+w,y+h),(0,255,0),2)
                disparity=matcher.compute(gray,cv.cvtColor(r,cv.COLOR_BGR2GRAY)).astype(np.float32)/16
                xyz=cv.reprojectImageTo3D(disparity,z['Q'])
                valid=(disparity>minimum)&(disparity<minimum+127)&(np.abs(disparity)>.1)&np.isfinite(xyz).all(2)&(xyz[:,:,2]>0)
                mx=max(1,int(w*.2)); my=max(1,int(h*.2))
                mask=valid[y+my:y+h-my,x+mx:x+w-mx]
                values=xyz[y+my:y+h-my,x+mx:x+w-mx,2][mask]
                fraction=float(mask.mean()) if mask.size else 0.
                if values.size>=20 and fraction>=.25:
                    status='TRACKED_DEPTH'
                    depth=float(np.median(values)); width=w*depth/z['P1'][0,0]; height=h*depth/z['P1'][1,1]
                    text=f'W {width:.1f} cm H {height:.1f} cm Z {depth:.1f} cm'
                else: text='Tracking ada; depth belum valid'
                cv.putText(view,text,(10,55),cv.FONT_HERSHEY_SIMPLEX,.55,(0,255,0),2)
                cv.putText(view,f'Template score {score:.2f}; ukuran ROI tetap',(10,80),cv.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1)
        now=time.monotonic(); fps=1/max(now-last_time,1e-6); last_time=now
        cv.putText(view,f'{"REC" if recording else "PREVIEW"} | FPS {fps:.1f} | {status}',(10,105),cv.FONT_HERSHEY_SIMPLEX,.5,(0,0,255) if recording else (0,255,255),2)
        if recording:
            raw_writer.write(np.hstack((frames[0][1],frames[1][1])))
            overlay_writer.write(view)
            coords=box if box is not None else ('','','','')
            csv_writer.writerow([record_count,frame_index,capture_time,status,score,depth,width,height,fraction,*coords])
            record_count+=1
            if record_count%15==0: csv_file.flush()
        frame_index+=1
        cv.imshow('Demo tracking',view)
        key=cv.waitKey(1)&255
        if key==ord('q') or cv.getWindowProperty('Demo tracking',cv.WND_PROP_VISIBLE)<1: break
        if key==ord('r'):
            if recording:
                raw_writer.release(); overlay_writer.release(); csv_file.close()
                raw_writer=overlay_writer=csv_file=None; recording=False
                print('Rekaman disimpan:',folder,'frame:',record_count)
            else:
                folder=Path('data/sessions')/('live_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
                folder.mkdir(parents=True)
                raw_writer=cv.VideoWriter(str(folder/'stereo.avi'),cv.VideoWriter_fourcc(*'MJPG'),a.fps,(2*size[0],size[1]))
                overlay_writer=cv.VideoWriter(str(folder/'tracking.avi'),cv.VideoWriter_fourcc(*'MJPG'),a.fps,size)
                if not raw_writer.isOpened() or not overlay_writer.isOpened(): raise RuntimeError('Gagal membuat file rekaman')
                csv_file=open(folder/'tracking.csv','w',newline=''); csv_writer=csv.writer(csv_file)
                csv_writer.writerow(['record_frame','session_frame','capture_host_s','status','template_score','median_Z_cm','width_cm','height_cm','valid_fraction','x','y','w','h'])
                csv_file.flush(); recording=True; record_count=0
                np.savez(folder/'calibration_used.npz',**z)
                (folder/'session.txt').write_text(f'left_index={a.left} right_index={a.right} nominal_fps={a.fps}\nRaw stereo.avi is unrectified SBS; tracking.avi is rectified annotated first camera.\nHost time is not exposure time. Tracking selection pauses acquisition. Files use nominal FPS.\nROI stays same pixel size; reselect after scale/orientation change. Units cm.\n',encoding='utf-8')
                print('Mulai merekam:',folder)
        if key==ord('s'):
            x,y,w,h=map(int,cv.selectROI('Pilih target',l,False,False)); cv.destroyWindow('Pilih target')
            if w>=10 and h>=10 and float(gray[y:y+h,x:x+w].std())>3:
                box=(x,y,w,h); template=gray[y:y+h,x:x+w].copy()
            else: print('Target batal/terlalu kecil/polos. Pilih area bertekstur.')
finally:
    if raw_writer is not None: raw_writer.release()
    if overlay_writer is not None: overlay_writer.release()
    if csv_file is not None: csv_file.close()
    for cam in cams: cam.release()
    cv.destroyAllWindows()
