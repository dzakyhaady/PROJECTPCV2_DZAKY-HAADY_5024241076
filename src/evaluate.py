"""Evaluate explicitly labelled manual/program measurement pairs in cm."""
import argparse
import csv
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('csv_file'); p.add_argument('--out',default='results/evaluation.md')
a=p.parse_args()
with open(a.csv_file,encoding='utf-8-sig',newline='') as source:
    rows=list(csv.DictReader(source))
if not rows: raise ValueError('CSV belum berisi pengukuran nyata')
lines=['# Evaluasi pengukuran','','| Ukuran | Manual (cm) | Program (cm) | Galat absolut (cm) | Galat (%) |','|---|---:|---:|---:|---:|']
errors=[]; percents=[]
for row in rows:
    manual=float(row['manual_cm']); measured=float(row['program_cm'])
    if not np.isfinite([manual,measured]).all() or manual<=0 or measured<=0:
        raise ValueError('Ukuran harus positif dan berhingga')
    error=abs(measured-manual); percent=100*error/manual
    errors.append(error); percents.append(percent)
    label=row['label'].replace('|','/').replace('\n',' ')
    lines.append(f'| {label} | {manual:.2f} | {measured:.2f} | {error:.2f} | {percent:.2f} |')
lines+=['',f'Jumlah pengukuran: {len(rows)}',f'MAE seluruh pengukuran: {np.mean(errors):.3f} cm',f'Rata-rata galat persentase: {np.mean(percents):.3f}%', '', 'Statistik gabungan dimensi berbeda; tetap bahas hasil tiap dimensi dan tiap jarak secara terpisah.']
out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text('\n'.join(lines),encoding='utf-8')
print('Evaluasi tersimpan:',out)
