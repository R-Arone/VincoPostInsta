"""Render editable Archpost compositions from local assets using Pillow."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

FONT_NAMES = {
    "sans": ("segoeui.ttf", "Arial.ttf", "DejaVuSans.ttf"),
    "sans-bold": ("segoeuib.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"),
    "serif": ("georgia.ttf", "Georgia.ttf", "DejaVuSerif.ttf"),
    "serif-bold": ("georgiab.ttf", "Georgia Bold.ttf", "DejaVuSerif-Bold.ttf"),
}
FORMATS = ("carousel", "infographic", "static", "reel")
FPS = 30


def local_asset(root, name):
    relative = Path(name)
    path = (root / relative).resolve()
    if relative.is_absolute() or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"asset missing or outside the composition directory: {name}")
    return path


@lru_cache(maxsize=96)
def load_font(name, size):
    for candidate in FONT_NAMES.get(name, (name,)):
        for folder in (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
                       Path("/System/Library/Fonts/Supplemental"),
                       Path("/usr/share/fonts/truetype/dejavu"), None):
            path = folder / candidate if folder else candidate
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    raise ValueError(f"could not load font {name}; specify a local TrueType or OpenType file")


def area(layer, image_size):
    x, y, width, height = layer["box"]
    if not (0 <= x < x + width <= image_size[0] and 0 <= y < y + height <= image_size[1]):
        raise ValueError(f"box outside canvas or empty: {layer['box']}")
    return x, y, width, height


def measure(draw, text, font):
    if not text:
        return (0, 0, 0, 0)
    return draw.textbbox((0, 0), text, font=font, anchor="ls")


def wrap_text(draw, text, font, width):
    def fits(line):
        left, _, right, _ = measure(draw, line, font)
        return right - left <= width

    lines = []
    for paragraph in str(text).split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}" if current else word
            if fits(candidate):
                current = candidate
            elif current and fits(word):
                lines.append(current)
                current = word
            else:
                return None
        lines.append(current)
    return lines


def draw_text(draw, layer, image_size, fonts, root):
    x, y, width, height = area(layer, image_size)
    font_name = layer.get("font", "sans")
    if font_name in fonts:
        font_name = str(local_asset(root, fonts[font_name]))
    elif font_name not in FONT_NAMES:
        raise ValueError(f"unknown font alias: {font_name}")
    size = layer["size"]
    min_size = layer.get("min_size", size)
    align = layer.get("align", "left")
    if not 1 <= min_size <= size or align not in {"left", "center", "right"}:
        raise ValueError("invalid text size range or alignment")
    for selected_size in range(size, min_size - 1, -1):
        font = load_font(font_name, selected_size)
        ascent, descent = font.getmetrics()
        step = ascent + descent + layer.get("line_gap", 0)
        if step <= 0:
            raise ValueError("line height must be positive")
        lines = wrap_text(draw, layer["text"], font, width)
        if lines is None:
            continue
        bounds = [measure(draw, line, font) for line in lines]
        top = min(i * step + bound[1] for i, bound in enumerate(bounds))
        bottom = max(i * step + bound[3] for i, bound in enumerate(bounds))
        if bottom - top > height:
            continue
        for i, (line, (left, _, right, _)) in enumerate(zip(lines, bounds)):
            slack = width - (right - left)
            offset = {"left": 0, "center": slack // 2, "right": slack}[align]
            draw.text(
                (x + offset - left, y + i * step - top), line,
                font=font, fill=layer.get("color", "#222222"), anchor="ls",
            )
        return
    raise ValueError(f"text does not fit at {min_size}px: {str(layer['text'])[:90]}")


def place_image(canvas, layer, root):
    x, y, width, height = area(layer, canvas.size)
    with Image.open(local_asset(root, layer["path"])) as source:
        asset = ImageOps.exif_transpose(source).convert("RGBA")
    fit = layer.get("fit", "cover")
    if fit == "cover":
        crop = tuple(layer.get("crop", (0.5, 0.5)))
        if len(crop) != 2 or not all(0 <= coordinate <= 1 for coordinate in crop):
            raise ValueError("crop anchor must contain two values between 0 and 1")
        placed = ImageOps.fit(asset, (width, height), Image.Resampling.LANCZOS, centering=crop)
    elif fit == "contain":
        placed = ImageOps.contain(asset, (width, height), Image.Resampling.LANCZOS)
        x += (width - placed.width) // 2
        y += (height - placed.height) // 2
    else:
        raise ValueError(f"unrecognized image fit: {fit}")
    canvas.paste(placed, (x, y), placed)


def render_scene(scene, size, fonts, root):
    canvas = Image.new("RGB", size, scene.get("background", "#FFFFFF"))
    draw = ImageDraw.Draw(canvas, "RGBA")
    for number, layer in enumerate(scene["layers"], 1):
        try:
            kind = layer["type"]
            if kind == "image":
                place_image(canvas, layer, root)
            elif kind == "rect":
                x, y, width, height = area(layer, size)
                draw.rectangle((x, y, x + width - 1, y + height - 1),
                               fill=ImageColor.getcolor(layer["fill"], "RGBA"))
            elif kind == "line":
                points = [tuple(point) for point in layer["points"]]
                if len(points) < 2 or not all(0 <= x < size[0] and 0 <= y < size[1] for x, y in points):
                    raise ValueError("line requires at least two points on the canvas")
                draw.line(points, fill=ImageColor.getcolor(layer["fill"], "RGBA"),
                          width=layer.get("width", 1), joint="curve")
            elif kind == "text":
                draw_text(draw, layer, size, fonts, root)
            else:
                raise ValueError(f"unrecognized layer: {kind}")
        except (KeyError, OSError, TypeError, ValueError) as error:
            raise ValueError(f"layer {number}: {error}") from error
    return canvas


def make_preview(paths, size, destination):
    width = 360
    height = round(width * size[1] / size[0])
    columns = 2 if len(paths) == 4 else min(len(paths), 3)
    rows = (len(paths) + columns - 1) // columns
    gap = 16
    preview = Image.new("RGB", (columns * (width + gap) + gap, rows * (height + gap) + gap),
                        "#DADAD6")
    for index, path in enumerate(paths):
        with Image.open(path) as slide:
            tile = slide.resize((width, height), Image.Resampling.LANCZOS)
        x = gap + (index % columns) * (width + gap)
        y = gap + (index // columns) * (height + gap)
        preview.paste(tile, (x, y))
    preview.save(destination)


def render_video(job, paths, frames, size):
    video = job / "reel.mp4"
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        # Paths here are renderer-generated relative names, never values from the composition.
        lines = ["ffconcat version 1.0"]
        for path, count in zip(paths, frames):
            lines += [f"file 'slides/{path.name}'", f"duration {count / FPS:.9f}"]
        lines.append(f"file 'slides/{paths[-1].name}'")
        playlist = job / "frames.ffconcat"
        playlist.write_text("\n".join(lines) + "\n", encoding="utf-8")
        result = subprocess.run(
            [ffmpeg, "-v", "error", "-f", "concat", "-safe", "1", "-i", playlist.name,
             "-t", f"{sum(frames) / FPS:.9f}", "-r", str(FPS), "-an", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", video.name],
            cwd=job, capture_output=True, check=False,
        )
        playlist.unlink()
        if result.returncode == 0 and video.is_file() and video.stat().st_size > 0:
            return "h264"
        video.unlink(missing_ok=True)
    try:
        import cv2
        import numpy as np
    except ImportError as error:
        raise ValueError("video encoder unavailable; use FFmpeg with H.264, OpenCV, or --frames-only") from error
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), FPS, size)
    if not writer.isOpened():
        raise ValueError("OpenCV could not open the video encoder; try FFmpeg or --frames-only")
    try:
        for path, count in zip(paths, frames):
            frame = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype="uint8"),
                                 cv2.IMREAD_COLOR)
            if frame is None:
                raise ValueError(f"cannot decode {path.name}")
            for _ in range(count):
                writer.write(frame)
    finally:
        writer.release()
    if not video.is_file() or video.stat().st_size == 0:
        raise ValueError("OpenCV did not write a video")
    return "mpeg4-part2"


def render(spec_path, output, frames_only):
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    post_format = spec.get("format", "carousel")
    if post_format not in FORMATS:
        raise ValueError(f"unknown format: {post_format}")
    is_reel = post_format == "reel"
    size = tuple(spec.get("size", (1080, 1920 if is_reel else 1350)))
    if (len(size) != 2 or not all(type(d) is int and 0 < d <= 8192 for d in size)
            or (is_reel and any(d % 2 for d in size))):
        raise ValueError("size must contain two positive pixel dimensions; use even dimensions for video")
    slides = spec["slides"]
    if not slides or (post_format == "static" and len(slides) != 1):
        raise ValueError("at least one slide is required, or exactly one for a static post")
    if output.exists():
        raise ValueError(f"output already exists: {output}; choose a new directory")
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=".archpost-", dir=output.parent) as staging:
        job = Path(staging) / "export"
        (job / "slides").mkdir(parents=True)
        paths, entries, frames = [], [], []
        for number, scene in enumerate(slides, 1):
            if not isinstance(scene.get("alt"), str) or not scene["alt"].strip():
                raise ValueError(f"slide {number}: add alt text")
            try:
                canvas = render_scene(scene, size, spec.get("fonts", {}), spec_path.parent)
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"slide {number}: {error}") from error
            path = job / "slides" / f"{number:02d}.png"
            canvas.save(path)
            paths.append(path)
            entry = {"file": f"slides/{path.name}", "alt": scene["alt"]}
            if is_reel:
                count = round(scene.get("seconds", 3) * FPS)
                if count < 1:
                    raise ValueError(f"scene {number}: seconds must represent at least one frame")
                frames.append(count)
                entry["frames"] = count
            entries.append(entry)
        make_preview(paths, size, job / "preview.png")
        manifest = {"format": post_format, "size": size, "slides": entries, "preview": "preview.png"}
        if is_reel:
            shutil.copyfile(paths[0], job / "cover.png")
            manifest.update({"cover": "cover.png", "fps": FPS, "frames": sum(frames)})
            if not frames_only:
                codec = render_video(job, paths, frames, size)
                manifest.update({"video": "reel.mp4", "codec": codec})
        (job / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
        job.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--frames-only", action="store_true")
    args = parser.parse_args()
    try:
        manifest = render(args.spec.resolve(), args.out.resolve(), args.frames_only)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"archpost: {error}\n")
    print(json.dumps(manifest, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
