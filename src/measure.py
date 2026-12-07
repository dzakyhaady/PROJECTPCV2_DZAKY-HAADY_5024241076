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
s=cv.StereoSGBM_create(minDisparity=0,numDisparities=a.num_disparities,blockSize=5,P1=8*25,P2=32*25,disp12MaxDiff=1,uniquenessRatio=10,speckleWindowSize=100,speckleRange=2)
c=cv.VideoCapture(a.video)
if not c.isOpened(): raise ValueError('Video tidak dapat dibuka')
Path('outputs').mkdir(exist_ok=True); rows=[]; frame=0
print('SPASI: jeda/ukur; klik dua ujung ukuran; ESC: keluar. Pengukuran manual berbantuan stereo.')
while True:
    ok,f=c.read()
    if not ok: break
    if f.shape[1]!=size[0]*2 or f.shape[0]!=size[1]: raise ValueError('Resolusi video harus sama dengan kalibrasi SBS')
    l=cv.remap(f[:,:size[0]],*m1,cv.INTER_LINEAR); r=cv.remap(f[:,size[0]:],*m2,cv.INTER_LINEAR)
    d=s.compute(cv.cvtColor(l,cv.COLOR_BGR2GRAY),cv.cvtColor(r,cv.COLOR_BGR2GRAY)).astype(np.float32)/16
    xyz=cv.reprojectImageTo3D(d,z['Q']); valid=(d>0)&(d<a.num_disparities-1)&np.isfinite(xyz).all(axis=2)&(xyz[:,:,2]>0)
    pair=np.hstack((l,r))
    for y in range(0,size[1],40): cv.line(pair,(0,y),(pair.shape[1]-1,y),(0,255,0),1)
    cv.imshow('Rectification',pair); cv.imshow('Disparity',np.uint8(np.clip(d/a.num_disparities,0,1)*255))
    key=cv.waitKey(30)&255
    if key==27: break
    if key==32:
        points=[]; view=l.copy()
        def click(event,x,y,flags,param):
            if event==cv.EVENT_LBUTTONDOWN and len(points)<2:
                patch=xyz[max(0,y-2):y+3,max(0,x-2):x+3]; mask=valid[max(0,y-2):y+3,max(0,x-2):x+3]
                if mask.sum()<5: print('Depth tidak valid; pilih area bertekstur dekat ujung.'); return
                points.append(np.median(patch[mask],axis=0)); cv.circle(view,(x,y),5,(0,0,255),-1)
        cv.namedWindow('Measure'); cv.setMouseCallback('Measure',click)
        while True:
            cv.imshow('Measure',view); k=cv.waitKey(20)&255
            if len(points)==2:
                distance=float(np.linalg.norm(points[1]-points[0])); depth=float(np.mean([v[2] for v in points]))
                print(f'Frame {frame}: panjang={distance:.2f} cm; Z rata-rata={depth:.2f} cm')
                rows.append([frame,distance,depth]); cv.imwrite(f'outputs/rectified_{frame}.png',pair); break
            if k==27: break
        cv.destroyWindow('Measure')
    frame+=1
c.release(); cv.destroyAllWindows()
with open('outputs/measurements.csv','w',newline='') as out:
    w=csv.writer(out); w.writerow(['frame','length_cm','mean_Z_cm']); w.writerows(rows)

