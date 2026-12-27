"""Make a three-frame board and optional synchronized A/B clip from aligned CFR shots."""
import argparse
from contextlib import ExitStack
from pathlib import Path

import av
from PIL import Image, ImageDraw, ImageFont


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("current", type=Path)
    p.add_argument("output", type=Path, help="New directory for review files")
    p.add_argument("--before", type=Path)
    p.add_argument("--frames", nargs=3, type=int, help="Three zero-based frame indices")
    args = p.parse_args()
    paths = [args.before, args.current] if args.before else [args.current]
    with ExitStack() as stack:
        clips = [stack.enter_context(av.open(str(path))) for path in paths]
        if not all(c.streams.video for c in clips):
            p.error("Each input must contain a video track.")
        videos = [c.streams.video[0] for c in clips]
        v = videos[-1]
        rate, count = v.average_rate, v.frames
        if not rate or rate <= 0 or count < 3:
            p.error("Use CFR MP4 clips with known frame count and at least three frames.")
        if any((s.average_rate, s.frames, s.width * v.height) !=
               (rate, count, s.height * v.width) for s in videos):
            p.error("Align frame rates, frame counts and aspect ratios before comparing.")
        picks = args.frames or [count // 10, count // 2, count * 9 // 10]
        if not 0 <= picks[0] < picks[1] < picks[2] < count:
            p.error(f"Choose three increasing frame numbers in 0..{count - 1}.")
        if args.output.exists():
            p.error("Choose a new output directory to preserve earlier reviews.")
        args.output.mkdir(parents=True)
        scale = 640 / max(v.width, v.height)
        w, h = (2 * round(x * scale / 2) for x in (v.width, v.height))
        if min(w, h) < 2:
            p.error('Unsupported aspect ratio.')
        title = 32
        labels = ("A   BEFORE", "B   AFTER") if args.before else ("SHOT",)
        font = ImageFont.load_default(size=16)
        stills = []
        if args.before:
            tmp = args.output / "compare.partial.mp4"
            movie = stack.enter_context(av.open(str(tmp), "w"))
            track = movie.add_stream("libx264", rate=rate)
            track.width, track.height = 2 * w, h + title
            track.pix_fmt = "yuv420p"
            track.options = {"crf": "17", "preset": "veryfast"}

        decoded = 0
        for i, frames in enumerate(zip(*(c.decode(video=0) for c in clips), strict=True)):
            if i == 0:
                starts = [f.pts for f in frames]
            for f, start in zip(frames, starts):
                if f.pts is None or abs((f.pts - start) * f.time_base * rate - i) > 0.05:
                    p.error(f"Uneven presentation timestamps at frame {i}. Check the source.")
            decoded += 1
            if not args.before and i not in picks:
                continue
            row = Image.new("RGB", (len(paths) * w, h + title), "#14171a")
            draw = ImageDraw.Draw(row)
            for col, (label, f) in enumerate(zip(labels, frames)):
                row.paste(f.to_image(width=w, height=h), (col * w, title))
                stamp = f"{label}     F{i:04d}    {float(i / rate):.3f} s"
                draw.text((col * w + 10, 6), stamp, fill="#ffd392" if col == 0 else "#99ebcf", font=font)
            if i in picks:
                stills.append(row)
            if args.before:
                movie.mux(track.encode(av.VideoFrame.from_image(row)))
        if decoded != count:
            p.error(f"Decoded {decoded} frames, expected {count}.")
        if args.before:
            movie.mux(track.encode())

    if args.before:
        tmp.rename(args.output / "compare.mp4")
    vertical = bool(args.before) and w >= h
    board = Image.new("RGB", (row.width, 3 * row.height) if vertical else (3 * row.width, row.height))
    for n, still in enumerate(stills):
        board.paste(still, (0, n * row.height) if vertical else (n * row.width, 0))
    board.save(args.output / "frames.png")
    print(f"{v.width}x{v.height} | {rate} fps | {count} frames | {float(count / rate):.3f} s")
    print(f"Frame picks {picks} | {args.output}")


if __name__ == "__main__":
    main()
