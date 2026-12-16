"""Automatically detect and track a standing person in a stereo recording.

Uses optical flow and a robust similarity transform, then stereo torso depth.
Height is a front-facing, upright body estimate, not anatomical pose detection.
"""
import argparse
import csv
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import cv2 as cv
import numpy as np
from calibration_io import load_calibration


def refine_body(image, box):
    """Remove detector padding using foreground segmentation; may reject ambiguity."""
    x, y, w, h = box
    x0, y0 = max(1, int(x)), max(1, int(y-.08*h))
    x1, y1 = min(image.shape[1]-1, int(x+w)), min(image.shape[0]-1, int(y+h))
    if x1-x0 < 10 or y1-y0 < 30:
        return None
    mask = np.zeros(image.shape[:2], np.uint8)
    cv.grabCut(image, mask, (x0, y0, x1-x0, y1-y0),
               np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64), 3, cv.GC_INIT_WITH_RECT)
    foreground = ((mask == cv.GC_FGD) | (mask == cv.GC_PR_FGD)).astype(np.uint8)
    # Suppress bright neutral floor and side furniture in the lower body area.
    hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
    yy, xx = np.indices(foreground.shape)
    lower = yy > y+.5*h
    floor = (hsv[:, :, 1] < 35) & (hsv[:, :, 2] > 160)
    side = np.abs(xx-(x+w/2)) > .28*w
    foreground[lower & (floor | side)] = 0
    count, labels, stats, _ = cv.connectedComponentsWithStats(foreground)
    candidates = []
    for label in range(1, count):
        bx, by, bw, bh, area = stats[label]
        # Reject a segmentation that has dropped the head or most of the legs.
        if bh < .85*h or by > y+.05*h or by+bh < y+.8*h or bw < .15*w or area < .08*w*h:
            continue
        if abs(bx+bw/2-(x+w/2)) > .3*w:
            continue
        candidates.append((area, np.array([bx, by, bw, bh], dtype=float)))
    return max(candidates, key=lambda item: item[0])[1] if candidates else None


def detect_person(image, detector, previous_box=None):
    boxes, scores = detector.detectMultiScale(
        image, winStride=(4, 4), padding=(8, 8), scale=1.03)
    candidates = []
    for box, confidence in zip(boxes, np.asarray(scores).reshape(-1)):
        x, y, w, h = map(float, box)
        # This recording's subject stands in the central aisle. Exclude short,
        # off-centre detections of seated people and furniture.
        center_x = (x+w/2)/image.shape[1]
        if h < image.shape[0]*.5 or h < 1.6*w or not .35 <= center_x <= .7:
            continue
        if previous_box is not None:
            px, py, pw, ph = previous_box
            inter = max(0, min(x+w, px+pw)-max(x, px))*max(0, min(y+h, py+ph)-max(y, py))
            overlap = inter/max(w*h+pw*ph-inter, 1)
            if overlap < .25:
                continue
            rank = overlap*3 + float(confidence)
        else:
            # Single standing foreground subject: prefer a large central detection.
            centrality = abs((x+w/2)/image.shape[1]-.5)
            rank = .1*float(confidence) + 5*h/image.shape[0] - 3*centrality
        candidates.append((rank, np.array([x, y, w, h])))
    if not candidates:
        return None
    return refine_body(image, max(candidates, key=lambda item: item[0])[1])


def features(gray, box):
    mask = np.zeros_like(gray)
    x, y, w, h = box
    # Interior torso avoids tracking floor and background near body boundaries.
    x0, x1 = max(0, int(x + .2*w)), min(gray.shape[1], int(x + .8*w))
    y0, y1 = max(0, int(y + .15*h)), min(gray.shape[0], int(y + .75*h))
    mask[y0:y1, x0:x1] = 255
    return cv.goodFeaturesToTrack(gray, 150, .01, 5, mask=mask)


def follow(previous, gray, points, box):
    if points is None or len(points) < 8:
        return None
    nxt, status, _ = cv.calcOpticalFlowPyrLK(previous, gray, points, None)
    if nxt is None:
        return None
    back, reverse, _ = cv.calcOpticalFlowPyrLK(gray, previous, nxt, None)
    if back is None:
        return None
    good = (status.ravel() == 1) & (reverse.ravel() == 1)
    good &= np.linalg.norm(back-points, axis=2).ravel() < 1.5
    if good.sum() < 8:
        return None
    transform, inliers = cv.estimateAffinePartial2D(
        points[good], nxt[good], method=cv.RANSAC, ransacReprojThreshold=2)
    if transform is None or inliers is None or inliers.mean() < .6:
        return None
    scale = float(np.hypot(transform[0, 0], transform[1, 0]))
    angle = abs(float(np.degrees(np.arctan2(transform[1, 0], transform[0, 0]))))
    if not .95 < scale < 1.05 or angle > 3:
        return None
    x, y, w, h = box
    center = transform @ np.array([x+w/2, y+h/2, 1])
    return np.array([center[0]-w*scale/2, center[1]-h*scale/2, w*scale, h*scale])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('video', nargs='?', default='data/sessions/subjek01_2/stereo.avi')
    p.add_argument('--calibration', default='calibration.npz')
    p.add_argument('--start-frame', type=int, default=0)
    p.add_argument('--roi', type=float, nargs=4, metavar=('X', 'Y', 'W', 'H'))
    p.add_argument('--headless', action='store_true', help='Process without windows')
    p.add_argument('--detect-every', type=int, default=10, help='Refresh person detector every N frames')
    p.add_argument('--max-frames', type=int, help='Optional processing limit')
    a = p.parse_args()
    if a.start_frame < 0 or (a.max_frames is not None and a.max_frames < 1):
        p.error('Frame awal harus >= 0 dan batas frame harus positif')
    if a.detect_every < 1:
        p.error('--detect-every harus positif')
    if a.roi and (a.roi[2] < 10 or a.roi[3] < 20):
        p.error('ROI terlalu kecil')
    z = load_calibration(a.calibration)
    if not hasattr(cv, 'HOGDescriptor'):
        p.error('Detektor HOG memerlukan OpenCV 4: instal opencv-python<5 sesuai requirements.txt')
    detector = cv.HOGDescriptor()
    detector.setSVMDetector(cv.HOGDescriptor_getDefaultPeopleDetector())
    size = tuple(map(int, z['size']))
    maps = [cv.initUndistortRectifyMap(z[f'K{i}'], z[f'D{i}'], z[f'R{i}'],
             z[f'P{i}'], size, cv.CV_32FC1) for i in (1, 2)]
    minimum = -128 if z['Q'][3, 2] < 0 else 0
    matcher = cv.StereoSGBM_create(minDisparity=minimum, numDisparities=128,
        blockSize=5, P1=200, P2=800, disp12MaxDiff=1, uniquenessRatio=10,
        speckleWindowSize=100, speckleRange=2)
    cap = cv.VideoCapture(a.video)
    if not cap.isOpened():
        raise ValueError(f'Video tidak dapat dibuka: {a.video}')
    fps = cap.get(cv.CAP_PROP_FPS)
    fps = fps if np.isfinite(fps) and fps > 0 else 30.
    cap.set(cv.CAP_PROP_POS_FRAMES, a.start_frame)
    folder = Path('outputs') / ('height_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    folder.mkdir(parents=True)
    np.savez(folder / 'calibration_used.npz', **z)
    writer = cv.VideoWriter(str(folder / 'tracking.avi'), cv.VideoWriter_fourcc(*'MJPG'), fps, size)
    if not writer.isOpened():
        cap.release()
        raise RuntimeError('Gagal membuat video keluaran')
    box = np.array(a.roi, dtype=float) if a.roi else None
    previous = points = None
    history = deque(maxlen=7)
    index, processed = a.start_frame, 0
    print('Deteksi tubuh otomatis; tidak perlu memilih kotak. Kalibrasi:', a.calibration)
    print('S deteksi ulang | SPASI jeda | Q/ESC keluar. Estimasi tubuh tegak sejajar kamera.')
    print('Keluaran:', folder.resolve())
    try:
        with open(folder / 'height.csv', 'w', newline='') as log:
            csvout = csv.writer(log)
            csvout.writerow(['frame', 'video_time_s', 'status', 'height_raw_cm',
                'height_median_cm', 'torso_Z_cm', 'valid_fraction', 'x', 'y', 'w', 'h', 'processing_fps'])
            while True:
                tick = time.perf_counter()
                ok, frame = cap.read()
                if not ok:
                    break
                if frame.shape[:2] != (size[1], size[0]*2):
                    raise ValueError('Resolusi video SBS berbeda dari kalibrasi; jangan resize sembarang')
                left, right = [cv.remap(frame[:, i*size[0]:(i+1)*size[0]], *maps[i], cv.INTER_LINEAR) for i in (0, 1)]
                gray = cv.cvtColor(left, cv.COLOR_BGR2GRAY)
                view = left.copy()
                if previous is not None and box is not None:
                    box = follow(previous, gray, points, box)
                if processed % a.detect_every == 0:
                    detected = detect_person(left, detector, box)
                    if detected is not None:
                        if box is None:
                            history.clear()
                        box = detected
                    elif box is not None:
                        # Detector confirmation is required to avoid persistent drift.
                        box = None
                status = 'LOST' if box is None else 'NO_DEPTH'
                raw = smooth = depth = fraction = None
                if box is not None:
                    x, y, w, h = box
                    clipped = x <= 1 or y <= 1 or x+w >= size[0]-1 or y+h >= size[1]-1
                    if x+w <= 0 or y+h <= 0 or x >= size[0] or y >= size[1]:
                        box = None
                        status = 'LOST'
                    else:
                        disparity = matcher.compute(gray, cv.cvtColor(right, cv.COLOR_BGR2GRAY)).astype(np.float32)/16
                        xyz = cv.reprojectImageTo3D(disparity, z['Q'])
                        valid = (disparity > minimum) & (disparity < minimum+127) & (np.abs(disparity) > .1)
                        valid &= np.isfinite(xyz).all(2) & (xyz[:, :, 2] > 0)
                        x0, x1 = max(0, int(x+.25*w)), min(size[0], int(x+.75*w))
                        y0, y1 = max(0, int(y+.2*h)), min(size[1], int(y+.65*h))
                        mask = valid[y0:y1, x0:x1]
                        values = xyz[y0:y1, x0:x1, 2][mask]
                        fraction = float(mask.mean()) if mask.size else 0.
                        status = 'CLIPPED' if clipped else 'NO_DEPTH'
                        if not clipped and len(values) >= 20 and fraction >= .25:
                            depth = float(np.median(values))
                            cluster = values[np.abs(values-depth) <= .1*depth]
                            if len(cluster) >= 20 and len(cluster)/len(values) >= .6:
                                depth = float(np.median(cluster))
                                raw = float(h*depth/z['P1'][1, 1])
                                history.append(raw)
                                smooth = float(np.median(history))
                                status = 'ESTIMATE'
                            else:
                                status = 'DEPTH_SPREAD'
                        cv.rectangle(view, (int(x), int(y)), (int(x+w), int(y+h)), (0, 255, 0), 2)
                if status != 'ESTIMATE':
                    history.clear()
                points = features(gray, box) if box is not None else None
                previous = gray
                speed = 1/max(time.perf_counter()-tick, 1e-6)
                text = f'Tinggi estimasi {smooth:.1f} cm | Z {depth:.1f} cm' if smooth is not None else f'{status}: menunggu tubuh lengkap / depth valid'
                cv.rectangle(view, (0, 0), (size[0], 78), (0, 0, 0), -1)
                for row, line in enumerate((text, f'Frame {index} | proses {speed:.1f} FPS | {status}', 'AUTO | S deteksi ulang | SPASI jeda | Q keluar')):
                    cv.putText(view, line, (8, 21+24*row), cv.FONT_HERSHEY_SIMPLEX, .48, (0, 255, 255), 1, cv.LINE_AA)
                writer.write(view)
                csvout.writerow([index, index/fps, status, raw, smooth, depth, fraction,
                    *(box.tolist() if box is not None else ['']*4), speed])
                processed += 1
                index += 1
                if processed == 1:
                    cv.imwrite(str(folder/'preview.jpg'), view)
                if not a.headless:
                    cv.imshow('Tracking tinggi rekaman', view)
                    key = cv.waitKey(max(1, int(1000/fps-(time.perf_counter()-tick)*1000))) & 255
                    if key == 32:
                        key = cv.waitKey(0) & 255
                    if key in (27, ord('q')):
                        break
                    if key == ord('s'):
                        previous = points = box = None
                        history.clear()
                if a.max_frames and processed >= a.max_frames:
                    break
    finally:
        cap.release()
        writer.release()
        cv.destroyAllWindows()
    print('Selesai:', processed, 'frame;', folder.resolve())


if __name__ == '__main__':
    main()
