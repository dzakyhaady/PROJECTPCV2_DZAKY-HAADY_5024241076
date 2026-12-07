from pathlib import Path
import cv2 as cv
import numpy as np
root=Path('data/sessions/papan01_12'); z=np.load('calibration.npz'); size=tuple(map(int,z['size']))
obj=np.zeros((54,3),np.float32); obj[:,:2]=np.mgrid[0:9,0:6].T.reshape(-1,2)*2.4
objects=[]; left=[]; right=[]; errors=[]; names=[]
for f in sorted((root/'left').glob('*.png')):
 a=cv.imread(str(f),0); b=cv.imread(str(root/'right'/f.name),0)
 ok1,c1=cv.findChessboardCornersSB(a,(9,6)); ok2,c2=cv.findChessboardCornersSB(b,(9,6))
 if not(ok1 and ok2): continue
 objects.append(obj.copy()); left.append(c1); right.append(c2); names.append(f.name)
 u1=cv.undistortPoints(c1,z['K1'],z['D1'],R=z['R1'],P=z['P1']).reshape(-1,2)
 u2=cv.undistortPoints(c2,z['K2'],z['D2'],R=z['R2'],P=z['P2']).reshape(-1,2)
 errors.append(np.abs(u1[:,1]-u2[:,1]))
print('Detected',len(objects),flush=True)
e1,k1,d1,_,_=cv.calibrateCamera(objects,left,size,None,None)
e2,k2,d2,_,_=cv.calibrateCamera(objects,right,size,None,None)
es,_,_,_,_,R,T,_,_=cv.stereoCalibrate(objects,left,right,k1,d1,k2,d2,size,flags=cv.CALIB_FIX_INTRINSIC)
err=np.concatenate(errors)
lines=['# Pemeriksaan kalibrasi papan01_12','', 'Pola 9 x 6; sisi kotak diasumsikan sesuai input pengguna 2.4 cm.',f'Pasangan terdeteksi: {len(objects)}',f'Resolusi: {size}',f'RMS kiri: {e1:.6f} px',f'RMS kanan: {e2:.6f} px',f'RMS stereo: {es:.6f} px',f'Baseline hitung ulang: {np.linalg.norm(T):.6f} cm',f'Baseline dari P2/P1 tersimpan: {abs(z["P2"][0,3]/z["P2"][0,0]):.6f} cm',f'Maks selisih K1 hitung ulang vs file: {np.abs(k1-z["K1"]).max():.8f}',f'Maks selisih K2 hitung ulang vs file: {np.abs(k2-z["K2"]).max():.8f}',f'Rectification |dy| mean: {err.mean():.6f} px',f'Rectification |dy| median: {np.median(err):.6f} px',f'Rectification |dy| P95: {np.percentile(err,95):.6f} px',f'Rectification |dy| max: {err.max():.6f} px','','Evaluasi pada gambar kalibrasi yang sama, bukan validasi independen. Tidak memvalidasi ukuran fisik kotak, sinkronisasi exposure, atau akurasi dimensi pada video.', '', '| Pasangan | Mean dy (px) | Max dy (px) |','|---|---:|---:|']
for name,e in zip(names,errors): lines.append(f'| {name} | {e.mean():.4f} | {e.max():.4f} |')
Path('results/calibration_review_papan01_12.md').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines[:17]))
