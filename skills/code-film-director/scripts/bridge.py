"""Render a rolling copper ball on a rigid bridge and on a flexing bridge."""
import argparse
from math import cos, hypot, pi, sin
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

W, H, FPS = 960, 540, 24
LEFT, RIGHT, DECK, R = 168, 792, 300, 83
X = np.arange(2 * W + 1) / 2    # Half-pixel samples, including the two supports.


def mode(x):
    return np.sin(pi * np.clip((x - LEFT) / (RIGHT - LEFT), 0, 1))


def motion(elastic):
    # Illustrative first bending mode. Both takes use the same driven horizontal travel.
    sag = velocity = angle = 0.0
    shape = mode(X)
    dx = np.arange(-2 * R, 2 * R + 1) / 2
    rim = np.sqrt(R * R - dx * dx)
    for frame in range(108):
        cx = 12 * frame - 96
        if elastic:
            for step in range(8):
                load = 83 * mode(cx - 12 + 1.5 * step)
                velocity += (64 * (load - sag) - 2.56 * velocity) / (8 * FPS)
                sag += velocity / (8 * FPS)
        deck = DECK + sag * shape
        # First contact of the whole lower semicircle, including on slopes.
        cy = np.min(np.interp(cx + dx, X, deck) - rim)
        if frame:
            angle += hypot(12, cy - last_y) / R
        last_y = cy
        yield deck, cx, cy, angle


def scenery():
    # A fixed, softly lit ravine behind the test span.
    y, x = np.mgrid[:2*H, :2*W] / 2
    sky = np.array([37, 68, 86]) + np.array([252, 145, 46]) * np.minimum(y / 325, 1)[..., None]
    sky += np.array([109, 69, 38]) * np.exp(-((x - 734)**2 + (y - 152)**2) / 42100)[..., None]
    sky += np.random.default_rng(17).normal(0, 1.8, y.shape)[..., None]
    im = Image.fromarray(np.clip(sky, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(im)
    d.ellipse((1390, 224, 1546, 380), '#ffefbe')
    for i, colour in enumerate(['#cc8763', '#955e4d', '#613f3f', '#32323a', '#192635']):
        t = X + i * 57
        ridge = 243 + i * 55 + 56 * np.sin(t*.012 + i) + 12 * np.sin(t*.056)
        ridge += 2 * np.sin(t*.33) + 4 * np.sin(t*.13)
        d.polygon([(0, 2*H), *zip(range(len(X)), (2*ridge).astype(int)), (2*W, 2*H)], colour)
    for anchor, sign in [(LEFT, -1), (RIGHT, 1)]:
        def plate(x, y, w, h, colour):
            a = anchor + sign*x
            d.rectangle((2*a-w, 2*y, 2*a+w, 2*y+2*h), colour)
        plate(65, 345, 191, 210, '#14202a')
        for n in range(6):
            plate(n*26, 379, 16, 165, '#2b3640')
        for y, w, c in [(365, 216, '#714738'), (352, 238, '#15202a'), (344, 243, '#ad6940')]:
            plate(65, y, w, 12, c)
        for r, c in [(23, '#171b21'), (18, '#846042'), (14, '#2c3138'), (7, '#edb476')]:
            d.ellipse((2*(anchor-r), 2*(335-r), 2*(anchor+r), 2*(335+r)), c)
    return im


def copper():
    # Analytic sphere normals and reflections of the sky, horizon and studio strips.
    y, x = (np.mgrid[-2*R:2*R, -2*R:2*R] + .5) / (2*R)
    r2 = x*x + y*y
    z = np.sqrt(np.clip(1-r2, 0, 1))
    u, v = 2*x*z, 2*y*z
    def shine(a, b, w, h):
        return np.exp(-((u-a)/w)**2 - ((v-b)/h)**2)
    light = .15 + .53*np.clip(-v, 0, 1) + .45*shine(0,.64,.98,.31)
    light += .94*shine(-.65,-.04,.14,.74) + .67*shine(.78,-.12,.18,.69)
    light += .49*shine(.03,-.23,.99,.062) + .78*(1-z)**4
    light += .42*shine(0,.92,1,.05) + .012*np.sin(600*y)
    rgb = np.array([252, 149, 83]) * light[..., None] + np.array([21, 10, 12])
    rgb += np.array([255, 225, 161]) * (2*shine(.51,-.69,.22,.13))[..., None]
    rgb += np.array([51, 72, 96]) * shine(-.3,-.85,.54,.32)[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')), Image.fromarray(r2 <= 1)


def paint(bg, ball, deck, cx, cy, angle):
    im = bg.copy()
    d = ImageDraw.Draw(im)
    # Trace both edges, keeping the upper contour on the contact curve.
    top = np.column_stack((2*X, np.rint(2*deck))).astype('int32')
    for offset, width, c in [(0, 30, '#271b1d'), (2, 20, '#91442c'), (2, 6, '#e89551'),
                             (10, 2, '#af6236'), (15, 1, '#d98142'), (23, 3, '#562f25')]:
        strip = np.vstack((top + [0, 2*offset], top[::-1] + [0, 2*(offset+width)]))
        d.polygon(strip.ravel().tolist(), c)
    for x in range(24, W, 48):
        y = round(2 * deck[x*2])
        d.line((2*x, y+3, 2*x, y+40), '#4b2922', 3)
        d.ellipse((2*x+7, y+19, 2*x+14, y+26), '#291e20')
    # The reflected light is fixed in space. Only the small brass plugs rotate.
    im.paste(ball[0], (2*(cx-R), round(2*(cy-R))), ball[1])
    for i in range(3):
        a = angle + i*2*pi/3
        x, y = 2*(cx + .68*R*cos(a)), 2*(cy + .68*R*sin(a))
        for r, c in [(10, '#482218'), (7, '#edae63'), (4, '#894222')]:
            d.ellipse((x-r, y-r, x+r, y+r), c)
    return im.resize((W, H), Image.Resampling.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('out', type=Path, nargs='?', default=Path('take'))
    out = p.parse_args().out
    if out.exists():
        p.error('Choose a new output folder. No files were changed.')
    out.mkdir(parents=True)
    bg, ball = scenery(), copper()
    for name, elastic in [('before', False), ('after', True)]:
        path = out / (name + '.mp4')
        with av.open(str(path), 'w') as film:
            track = film.add_stream('libx264', rate=FPS)
            track.width, track.height, track.pix_fmt = W, H, 'yuv420p'
            track.options = {'crf': '16', 'preset': 'veryfast'}
            for pose in motion(elastic):
                image = paint(bg, ball, *pose)
                film.mux(track.encode(av.VideoFrame.from_image(image)))
            film.mux(track.encode())
        print(path)


if __name__ == '__main__':
    main()
