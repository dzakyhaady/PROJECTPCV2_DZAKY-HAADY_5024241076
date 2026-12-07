"""Read project NPZ calibration or OpenCV YAML examples."""
from pathlib import Path
import cv2 as cv
import numpy as np

def load_calibration(path, unit=None):
    if Path(path).suffix.lower()=='.npz':
        with np.load(path) as source:
            return {k:source[k].copy() for k in source.files}
    if unit is None:
        raise ValueError('YAML tidak mencantumkan satuan. Tentukan --yaml-unit m, cm, atau mm berdasarkan pembuat kalibrasi.')
    fs=cv.FileStorage(str(path),cv.FILE_STORAGE_READ)
    if not fs.isOpened(): raise ValueError('Kalibrasi tidak dapat dibuka')
    mapping={'K1':'mtx_left','D1':'dist_left','K2':'mtx_right','D2':'dist_right','R1':'R1','R2':'R2','P1':'P1','P2':'P2','Q':'Q','size':'image_size'}
    try:
        result={k:fs.getNode(v).mat() for k,v in mapping.items()}
    finally:
        fs.release()
    for key,value in result.items():
        if value is None: raise ValueError('Matriks YAML tidak tersedia: '+mapping[key])
    result['size']=result['size'].reshape(-1).astype(int)
    # Scale homogeneous reconstruction XYZ, leaving the denominator unchanged.
    result['Q'][:3,:]*={'m':100.,'cm':1.,'mm':0.1}[unit]
    return result
