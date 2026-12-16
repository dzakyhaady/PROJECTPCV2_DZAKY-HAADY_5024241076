"""Person segmentation and red held-object measurement using OpenCV/NumPy."""
from pathlib import Path
import cv2 as cv
import numpy as np


class PersonSegmenter:
    def __init__(self, path):
        if not Path(path).is_file():
            raise FileNotFoundError(f'Model segmentasi tidak ditemukan: {path}; lihat models/README.md')
        self.net = cv.dnn.readNet(str(path))

    def infer(self, image):
        self.net.setInput(cv.dnn.blobFromImage(image, 1/127.5, (192, 192),
            (127.5, 127.5, 127.5), swapRB=True))
        prediction = self.net.forward()[0]
        probability = cv.resize(prediction[1], (image.shape[1], image.shape[0]))
        mask = (probability > .55).astype(np.uint8)
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, labels, stats, centers = cv.connectedComponentsWithStats(mask)
        choices = []
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            cx = centers[i][0]/image.shape[1]
            if h < .45*image.shape[0] or y > .45*image.shape[0] or area < 1800 or not .28 < cx < .75:
                continue
            score = h/image.shape[0]*4 - abs(cx-.48)*3 + area/image.size
            choices.append((score, i))
        if not choices:
            return None
        return (labels == max(choices)[1]).astype(np.uint8)*255


def point3d(x, y, depth, projection):
    return np.array([(x-projection[0, 2])*depth/projection[0, 0],
        (y-projection[1, 2])*depth/projection[1, 1], depth], dtype=float)


def band_depth(depth, mask, y0, y1):
    ys, xs = np.where(mask[y0:y1] > 0)
    if len(xs) < 10:
        return None
    ys = ys+y0
    # Interior columns avoid mixed disparity at silhouette boundaries.
    middle = (xs >= np.percentile(xs, 20)) & (xs <= np.percentile(xs, 80))
    xs, ys = xs[middle], ys[middle]
    samples = depth[ys, xs]
    good = np.isfinite(samples)
    if good.sum() < 10 or good.mean() < .25:
        return None
    samples = samples[good]
    center = float(np.median(samples))
    cluster = samples[np.abs(samples-center) <= .08*center]
    if len(cluster) < 10 or len(cluster)/len(samples) < .55:
        return None
    return float(np.median(xs)), float(np.median(cluster))


def measure_person(mask, depth, projection):
    x, y, w, h = cv.boundingRect(mask)
    if x <= 1 or y <= 2 or x+w >= mask.shape[1]-1 or y+h >= mask.shape[0]-2:
        return 'CLIPPED', None
    band = max(12, int(.10*h))
    head = band_depth(depth, mask, y+2, min(y+h, y+band))
    foot = band_depth(depth, mask, max(y, y+h-band), y+h-1)
    if head is None or foot is None:
        return 'NO_ENDPOINT_DEPTH', None
    if min(head[1], foot[1]) < 140 or max(head[1], foot[1]) > 600:
        return 'DEPTH_OUT_OF_SCENE', None
    head_point = point3d(head[0], y, head[1], projection)
    foot_point = point3d(foot[0], y+h-1, foot[1], projection)
    # Large depth discontinuities often indicate floor/background contamination.
    if abs(head[1]-foot[1]) > .25*np.mean([head[1], foot[1]]):
        return 'DEPTH_SPREAD', None
    height = float(np.linalg.norm(foot_point-head_point))
    return 'ESTIMATE', dict(height=height, Z=float(np.mean([head[1], foot[1]])),
        head=(int(head[0]), y), foot=(int(foot[0]), y+h-1), head_Z=head[1], foot_Z=foot[1])


def held_object(image, body, depth, projection):
    if body is None:
        return 'NO_PERSON', None
    x, y, w, h = cv.boundingRect(body)
    hsv = cv.cvtColor(image, cv.COLOR_BGR2HSV)
    red_seed = (((hsv[:, :, 0] < 16) | (hsv[:, :, 0] > 165)) &
        (hsv[:, :, 1] > 105) & (hsv[:, :, 2] > 55)).astype(np.uint8)*255
    strict_red = ((hsv[:, :, 0] < 12) | (hsv[:, :, 0] > 170)) & (hsv[:, :, 1] > 115)
    yellow = (hsv[:, :, 0] >= 16) & (hsv[:, :, 0] < 42) & (hsv[:, :, 1] > 125) & (hsv[:, :, 2] > 90)
    red = np.where((red_seed > 0) | yellow, 255, 0).astype(np.uint8)
    roi = np.zeros_like(red)
    # Search near torso/hands; exclude unrelated red objects elsewhere in room.
    xa, xb = max(0, x-int(.2*w)), min(image.shape[1], x+int(1.2*w))
    ya, yb = y+int(.16*h), min(image.shape[0], y+int(.7*h))
    roi[ya:yb, xa:xb] = 255
    roi &= cv.dilate(body, np.ones((41, 41), np.uint8))
    red &= roi
    fine = cv.morphologyEx(red, cv.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    red = cv.morphologyEx(red, cv.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    contours, _ = cv.findContours(red, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    fine_contours, _ = cv.findContours(fine, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    contours = list(contours)+list(fine_contours)
    # Printed cover graphics split a red/yellow box into several color islands.
    # Group nearby islands around a red seed before fitting the visible face.
    pieces = [c for c in contours if 30 < cv.contourArea(c) < .3*w*h]
    grouped = []
    for seed_contour in pieces:
        sx, sy, sw, sh = cv.boundingRect(seed_contour)
        if not np.any(red_seed[sy:sy+sh, sx:sx+sw]):
            continue
        center = np.array([sx+sw/2, sy+sh/2])
        neighbors = []
        for piece in pieces:
            px, py, pw, ph = cv.boundingRect(piece)
            if np.linalg.norm(np.array([px+pw/2, py+ph/2])-center) <= max(30, .13*h):
                neighbors.append(piece)
        if len(neighbors) > 1:
            grouped.append(cv.convexHull(np.vstack(neighbors)))
    contours = list(contours)+grouped
    candidates = []
    for contour in contours:
        area = cv.contourArea(contour)
        if area < 100 or area > .3*w*h:
            continue
        rect = cv.minAreaRect(contour)
        rw, rh = rect[1]
        if min(rw, rh) < 8 or not 1.15 <= max(rw, rh)/min(rw, rh) <= 3:
            continue
        if area/(rw*rh) < .55:
            continue
        component = np.zeros_like(red)
        cv.drawContours(component, [contour], -1, 255, -1)
        if np.count_nonzero((component > 0) & (red_seed > 0)) < .12*area:
            continue
        if np.count_nonzero((component > 0) & strict_red) < .01*area:
            continue
        candidates.append((area, rect))
    if not candidates:
        return 'NOT_VISIBLE', None
    rect = max(candidates, key=lambda v: v[0])[1]
    corners = cv.boxPoints(rect)
    inside = np.zeros_like(red)
    cv.fillConvexPoly(inside, corners.astype(np.int32), 255)
    inside = cv.erode(inside, np.ones((5, 5), np.uint8))
    values = depth[(inside > 0) & np.isfinite(depth)]
    if len(values) < 20:
        return 'NO_DEPTH', dict(corners=corners)
    z = float(np.median(values))
    if z < 140 or z > 600:
        return 'DEPTH_OUT_OF_SCENE', dict(corners=corners)
    torso = depth[y+int(.2*h):y+int(.55*h), x+int(.2*w):x+int(.8*w)]
    torso_mask = body[y+int(.2*h):y+int(.55*h), x+int(.2*w):x+int(.8*w)] > 0
    person_values = torso[torso_mask & np.isfinite(torso)]
    if len(person_values) >= 30:
        person_z = float(np.median(person_values))
        if not .65*person_z < z < 1.15*person_z:
            return 'NOT_ASSOCIATED', None
    stable = values[np.abs(values-z) < .08*z]
    if len(stable) < .6*len(values):
        return 'DEPTH_SPREAD', dict(corners=corners)
    z = float(np.median(stable))
    points = [point3d(px, py, z, projection) for px, py in corners]
    sides = [float(np.linalg.norm(points[(i+1)%4]-points[i])) for i in (0, 1)]
    return 'ESTIMATE', dict(corners=corners, short=min(sides), long=max(sides), Z=z)
