"""Automatic stereo foreground contour and height overlay, OpenCV/NumPy only."""
import argparse
import csv
import time
from collections import deque, Counter
from datetime import datetime
from pathlib import Path
import cv2 as cv
import numpy as np
from calibration_io import load_calibration
from stereo_subject import PersonSegmenter, measure_person, held_object


class Stereo:
    def __init__(self, path):
        self.z = load_calibration(path)
        self.size = tuple(map(int, self.z['size']))
        self.maps = [cv.initUndistortRectifyMap(self.z[f'K{i}'], self.z[f'D{i}'],
            self.z[f'R{i}'], self.z[f'P{i}'], self.size, cv.CV_32FC1) for i in (1, 2)]
        self.minimum = -128 if self.z['Q'][3, 2] < 0 else 0
        self.matcher = cv.StereoSGBM_create(minDisparity=self.minimum, numDisparities=128,
            blockSize=5, P1=200, P2=800, disp12MaxDiff=1, uniquenessRatio=10,
            speckleWindowSize=100, speckleRange=2)

    def process(self, frame):
        w, h = self.size
        if frame.shape[:2] != (h, 2*w):
            raise ValueError('Resolusi video tidak sesuai kalibrasi SBS')
        left, right = [cv.remap(frame[:, i*w:(i+1)*w], *self.maps[i], cv.INTER_LINEAR) for i in (0, 1)]
        disp = self.matcher.compute(cv.cvtColor(left, cv.COLOR_BGR2GRAY),
            cv.cvtColor(right, cv.COLOR_BGR2GRAY)).astype(np.float32)/16
        xyz = cv.reprojectImageTo3D(disp, self.z['Q'])
        valid = (disp > self.minimum) & (disp < self.minimum+127) & (np.abs(disp) > .1)
        depth = xyz[:, :, 2]
        valid &= np.isfinite(depth) & (depth > 30) & (depth < 1200)
        return left, disp, np.where(valid, depth, np.nan)


def label(view, text, pos, color=(255, 255, 255), scale=.48):
    (w, h), baseline = cv.getTextSize(text, cv.FONT_HERSHEY_SIMPLEX, scale, 1)
    x, y = pos
    x = max(0, min(x, view.shape[1]-w-6))
    y = max(h+4, min(y, view.shape[0]-baseline-2))
    cv.rectangle(view, (x, y-h-4), (x+w+5, y+baseline+2), (0, 0, 0), -1)
    cv.putText(view, text, (x+2, y), cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('video', nargs='?', default='data/sessions/subjek01_2/stereo.avi')
    p.add_argument('--calibration', default='calibration.npz')
    p.add_argument('--headless', action='store_true')
    p.add_argument('--start-frame', type=int, default=0)
    p.add_argument('--max-frames', type=int)
    p.add_argument('--model', default='models/human_segmentation_pphumanseg_2023mar.onnx')
    a = p.parse_args()
    if a.start_frame < 0 or (a.max_frames is not None and a.max_frames < 1):
        p.error('Parameter jumlah frame/sampel tidak valid')
    cv.setNumThreads(4)
    stereo = Stereo(a.calibration)
    segmenter = PersonSegmenter(a.model)
    cap = cv.VideoCapture(a.video)
    if not cap.isOpened():
        raise ValueError('Video tidak dapat dibuka')
    print('Segmentasi manusia OpenCV DNN + pengukuran stereo kepala/kaki + objek merah...', flush=True)
    cap.set(cv.CAP_PROP_POS_FRAMES, a.start_frame)
    fps = cap.get(cv.CAP_PROP_FPS) or 30
    out = Path('outputs')/('contour_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir(parents=True)
    writer = cv.VideoWriter(str(out/'tracking.mp4'), cv.VideoWriter_fourcc(*'mp4v'), fps, stereo.size)
    if not writer.isOpened():
        cap.release()
        raise RuntimeError('Tidak dapat membuat MP4 keluaran')
    np.savez(out/'calibration_used.npz', **stereo.z)
    history = deque(maxlen=60)
    last_valid_frame = None
    statuses = Counter()
    object_statuses = Counter()
    saved_sample = False
    frame_index = a.start_frame
    print('Keluaran:', out.resolve(), flush=True)
    try:
        with (out/'height.csv').open('w', newline='') as log:
            csvout = csv.writer(log)
            csvout.writerow(['frame', 'time_s', 'status', 'height_cm', 'median_height_cm',
                'Z_cm', 'x', 'y', 'w', 'h', 'processing_fps', 'head_Z_cm', 'foot_Z_cm',
                'object_status', 'object_short_cm', 'object_long_cm', 'object_Z_cm',
                'last_valid_height_cm', 'last_valid_frame'])
            while True:
                tick = time.perf_counter()
                ok, frame = cap.read()
                if not ok:
                    break
                left, disparity, depth = stereo.process(frame)
                mask = segmenter.infer(left)
                view = left.copy()
                status = 'NO_PERSON'
                raw = median = zbody = None
                box = ['']*4
                result = None
                if mask is not None:
                    contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
                    contour = max(contours, key=cv.contourArea)
                    x, y, w, h = cv.boundingRect(contour)
                    box = [x, y, w, h]
                    cv.drawContours(view, [contour], -1, (0, 255, 0), 2)
                    status, result = measure_person(mask, depth, stereo.z['P1'])
                    if result is not None:
                        raw, zbody = result['height'], result['Z']
                        history.append(raw)
                        median = float(np.median(history))
                        last_valid_frame = frame_index
                        arrow_x = min(stereo.size[0]-12, x+w+12)
                        cv.line(view, (x, y), (arrow_x, y), (0, 255, 255), 2)
                        cv.line(view, (x, y+h), (arrow_x, y+h), (0, 255, 255), 2)
                        cv.arrowedLine(view, (arrow_x, y), (arrow_x, y+h), (0, 255, 255), 2, tipLength=.03)
                        cv.arrowedLine(view, (arrow_x, y+h), (arrow_x, y), (0, 255, 255), 2, tipLength=.03)
                        for point in (result['head'], result['foot']):
                            cv.circle(view, point, 4, (255, 255, 0), -1)
                        label(view, f'{median:.1f} cm', (arrow_x+6, y+h//2), (0, 255, 255))
                object_status, obj = held_object(left, mask, depth, stereo.z['P1'])
                object_statuses[object_status] += 1
                if obj is not None:
                    corners = obj['corners'].astype(np.int32)
                    cv.polylines(view, [corners], True, (255, 0, 255), 2)
                    object_text = f"Objek {obj['short']:.1f} x {obj['long']:.1f} cm" if object_status == 'ESTIMATE' else 'Objek: depth belum valid'
                    label(view, object_text, (int(corners[:, 0].min()), int(corners[:, 1].min())-7), (255, 0, 255))
                last_height = float(np.median(history)) if history else None
                statuses[status] += 1
                speed = 1/max(time.perf_counter()-tick, 1e-6)
                lines = [f'Frame {frame_index} t={frame_index/fps:.2f}s',
                    f'Tinggi: {median:.1f} cm | frame ini {raw:.1f}' if raw is not None else
                        (f'Terakhir valid: {last_height:.1f} cm @ frame {last_valid_frame}' if last_height is not None else 'Menunggu pengukuran tubuh lengkap'),
                    f'Jarak Z: {zbody:.1f} cm' if zbody is not None else 'Menunggu tubuh lengkap dan depth valid',
                    f'Objek: {object_status}',
                    f'{status} | {speed:.1f} FPS | SPASI jeda | Q keluar']
                for row, text in enumerate(lines):
                    label(view, text, (8, 17+20*row))
                heat = cv.applyColorMap(np.uint8(np.nan_to_num(np.clip(np.abs(disparity)/128, 0, 1))*255), cv.COLORMAP_JET)
                heat[~np.isfinite(depth)] = 0
                thumb = cv.resize(heat, (160, 120))
                view[5:125, -165:-5] = thumb
                cv.rectangle(view, (view.shape[1]-166, 4), (view.shape[1]-5, 125), (255, 255, 255), 1)
                writer.write(view)
                csvout.writerow([frame_index, frame_index/fps, status, raw, median, zbody, *box, speed,
                    result['head_Z'] if result else '', result['foot_Z'] if result else '', object_status,
                    obj.get('short', '') if obj else '', obj.get('long', '') if obj else '', obj.get('Z', '') if obj else '',
                    last_height, last_valid_frame])
                if raw is not None and not saved_sample:
                    cv.imwrite(str(out/'sample.jpg'), view)
                    saved_sample = True
                if frame_index % 100 == 0:
                    log.flush()
                frame_index += 1
                if not a.headless:
                    cv.imshow('Tinggi tubuh - kontur stereo', view)
                    key = cv.waitKey(max(1, int(1000/fps-(time.perf_counter()-tick)*1000))) & 255
                    if key == 32:
                        key = cv.waitKey(0) & 255
                    if key in (27, ord('q')):
                        break
                if a.max_frames and frame_index-a.start_frame >= a.max_frames:
                    break
    finally:
        cap.release()
        writer.release()
        cv.destroyAllWindows()
    (out/'summary.txt').write_text('Body: '+str(dict(statuses))+'\nObject: '+str(dict(object_statuses))+
        '\nPPHumanSeg via OpenCV DNN; head/foot stereo geometry; red object visible-face dimensions.\n', encoding='utf-8')
    print('Selesai:', dict(statuses), out.resolve(), flush=True)


if __name__ == '__main__':
    main()
