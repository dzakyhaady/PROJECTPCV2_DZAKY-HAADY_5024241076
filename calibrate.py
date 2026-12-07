import argparse
from pathlib import Path
import cv2 as cv
import numpy as np

p=argparse.ArgumentParser(description='Kalibrasi stereo dari pasangan gambar chessboard')
p.add_argument('--left',default='data/calibration/left'); p.add_argument('--right',default='data/calibration/right')
p.add_argument('--cols',type=int,required=True); p.add_argument('--rows',type=int,required=True)
p.add_argument('--square-cm',type=float,required=True); p.add_argument('--out',default='calibration.npz')
a=p.parse_args()
left=sorted(Path(a.left).glob('*.png')); right={x.name:x for x in Path(a.right).glob('*.png')}
obj=np.zeros((a.rows*a.cols,3),np.float32); obj[:,:2]=np.mgrid[0:a.cols,0:a.rows].T.reshape(-1,2)*a.square_cm
objects=[]; lp=[]; rp=[]; size=None
for f in left:
    if f.name not in right: continue
    l=cv.imread(str(f),0); r=cv.imread(str(right[f.name]),0)
    if l is None or r is None: continue
    if l.shape!=r.shape: raise ValueError('Resolusi kiri dan kanan berbeda')
    current=(l.shape[1],l.shape[0])
    if size is not None and current!=size: raise ValueError('Resolusi gambar tidak konsisten')
    size=current
    ok1,c1=cv.findChessboardCornersSB(l,(a.cols,a.rows)); ok2,c2=cv.findChessboardCornersSB(r,(a.cols,a.rows))
    if ok1 and ok2: objects.append(obj.copy()); lp.append(c1); rp.append(c2)
if len(objects)<12: raise ValueError('Perlu minimal 12 pasangan valid; disarankan 20–30')
e1,k1,d1,_,_=cv.calibrateCamera(objects,lp,size,None,None)
e2,k2,d2,_,_=cv.calibrateCamera(objects,rp,size,None,None)
es,k1,d1,k2,d2,R,T,E,F=cv.stereoCalibrate(objects,lp,rp,k1,d1,k2,d2,size,flags=cv.CALIB_FIX_INTRINSIC)
r1,r2,p1,p2,Q,_,_=cv.stereoRectify(k1,d1,k2,d2,size,R,T,alpha=0)
np.savez(a.out,K1=k1,D1=d1,K2=k2,D2=d2,R1=r1,R2=r2,P1=p1,P2=p2,Q=Q,size=size)
print('Pasangan:',len(objects),'RMS kiri/kanan/stereo (px):',e1,e2,es,'Baseline cm:',np.linalg.norm(T))
