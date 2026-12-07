import argparse,csv
from pathlib import Path
import cv2 as cv
import numpy as np
from calibration_io import load_calibration
p=argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('--calibration',default='calibration.npz'); p.add_argument('--num-disparities',type=int,default=128); p.add_argument('--yaml-unit',choices=['m','cm','mm']); a=p.parse_args()
if a.num_disparities<=0 or a.num_disparities%16: raise ValueError('num-disparities harus kelipatan 16 positif')
z=load_calibration(a.calibration,a.yaml_unit); size=tuple(map(int,z['size']))
m1=cv.initUndistortRectifyMap(z['K1'],z['D1'],z['R1'],z['P1'],size,cv.CV_32FC1)
m2=cv.initUndistortRectifyMap(z['K2'],z['D2'],z['R2'],z['P2'],size,cv.CV_32FC1)
# Follow the calibrated baseline direction; some sessions store physical right first.
min_disp=-a.num_disparities if z['Q'][3,2]<0 else 0
print('Rentang disparity:',min_disp,'sampai',min_disp+a.num_disparities-1)
s=cv.StereoSGBM_create(minDisparity=min_disp,numDisparities=a.num_disparities,blockSize=5,P1=8*25,P2=32*25,disp12MaxDiff=1,uniquenessRatio=10,speckleWindowSize=100,speckleRange=2)
c=cv.VideoCapture(a.video)
if not c.isOpened(): raise ValueError('Video tidak dapat dibuka')
Path('outputs').mkdir(exist_ok=True); rows=[]; frame=0
from datetime import datetime
run_id=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
csv_path=Path('outputs')/f'measurements_box_{run_id}.csv'
header=['frame','width_cm','height_cm','median_Z_cm','valid_fraction_center','x','y','width_px','height_px']
print('SPASI: jeda, DRAG kotak lalu ENTER. Hasil: ENTER simpan/lanjut, R ulang, ESC batal. ESC saat video: keluar.')
print('Estimasi kotak pada bidang sejajar kamera memakai median depth pusat ROI. Bukan ukuran kontur atau dimensi tersembunyi.')
while True:
    ok,f=c.read()
    if not ok: break
    if f.shape[1]!=size[0]*2 or f.shape[0]!=size[1]: raise ValueError('Resolusi video harus sama dengan kalibrasi SBS')
    l=cv.remap(f[:,:size[0]],*m1,cv.INTER_LINEAR); r=cv.remap(f[:,size[0]:],*m2,cv.INTER_LINEAR)
    d=s.compute(cv.cvtColor(l,cv.COLOR_BGR2GRAY),cv.cvtColor(r,cv.COLOR_BGR2GRAY)).astype(np.float32)/16
    xyz=cv.reprojectImageTo3D(d,z['Q']); valid=(d>min_disp)&(d<min_disp+a.num_disparities-1)&(np.abs(d)>0.1)&np.isfinite(xyz).all(axis=2)&(xyz[:,:,2]>0)
    pair=np.hstack((l,r))
    for y in range(0,size[1],40): cv.line(pair,(0,y),(pair.shape[1]-1,y),(0,255,0),1)
    cv.imshow('Rectification',pair); cv.imshow('Disparity',np.uint8(np.where(valid,np.clip(np.abs(d)/a.num_disparities,0,1),0)*255))
    key=cv.waitKey(30)&255
    if key==27: break
    if key==32:
        while True:
            x,y,w,h=map(int,cv.selectROI('Measure - drag kotak lalu ENTER',l,showCrosshair=True,fromCenter=False))
            cv.destroyWindow('Measure - drag kotak lalu ENTER')
            if w<2 or h<2: break
            # Use interior depth to avoid mixed silhouette edges. Assumes one front-facing surface.
            margin_x=max(1,int(w*.2)); margin_y=max(1,int(h*.2))
            x0,x1=x+margin_x,x+w-margin_x
            y0,y1=y+margin_y,y+h-margin_y
            mask=valid[y0:y1,x0:x1]
            depths=xyz[y0:y1,x0:x1,2][mask]
            fraction=float(mask.mean()) if mask.size else 0.
            if depths.size<20 or fraction<.25:
                print('Depth pusat kotak kurang valid. Ulangi pada objek bertekstur atau frame lain; ESC pada pemilihan kotak untuk batal.')
                continue
            depth=float(np.median(depths))
            width=float(w*depth/z['P1'][0,0]); height=float(h*depth/z['P1'][1,1])
            spread=float(np.percentile(depths,90)-np.percentile(depths,10))
            view=l.copy(); cv.rectangle(view,(x,y),(x+w,y+h),(0,255,0),2)
            cv.putText(view,f'Lebar {width:.2f} cm | Tinggi {height:.2f} cm',(10,25),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,0),2)
            cv.putText(view,f'Z median {depth:.2f} cm | ENTER simpan, R ulang, ESC batal',(10,50),cv.FONT_HERSHEY_SIMPLEX,.45,(0,255,255),1)
            print(f'Frame {frame}: lebar={width:.2f} cm; tinggi={height:.2f} cm; Z={depth:.2f} cm; depth valid pusat={fraction:.0%}')
            if spread>.2*depth: print('PERHATIAN: sebaran depth besar; ROI mungkin berisi latar atau beberapa bidang. Periksa sebelum menyimpan.')
            cv.imshow('Hasil kotak',view)
            while True:
                k=cv.waitKey(20)&255
                if k in (10,13,27,ord('r')): break
                if cv.getWindowProperty('Hasil kotak',cv.WND_PROP_VISIBLE)<1:
                    k=27; break
            cv.destroyWindow('Hasil kotak')
            if k==ord('r'): continue
            if k in (10,13):
                rows.append([frame,width,height,depth,fraction,x,y,w,h])
                stem=f'{run_id}_{len(rows):03d}_frame{frame}'
                cv.imwrite(f'outputs/box_{stem}.png',view)
                cv.imwrite(f'outputs/rectified_{stem}.png',pair)
                with open(csv_path,'w',newline='') as out:
                    writer=csv.writer(out); writer.writerow(header); writer.writerows(rows)
                print('Tersimpan:',csv_path)
            break
    frame+=1
c.release(); cv.destroyAllWindows()
print('Pengukuran tersimpan:',len(rows),'baris;',csv_path if rows else 'belum ada hasil yang disimpan')
