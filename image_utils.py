from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageDraw

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}


def allowed_file(filename: str) -> bool:
    """Проверяет, что расширение файла относится к изображениям."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def apply_shift_clockwise(image: Image.Image) -> Image.Image:
    """Разбивает изображение на 4 части и сдвигает части по часовой стрелке."""
    source = image.convert("RGB")
    width, height = source.size
    middle_x = width // 2
    middle_y = height // 2

    boxes = {
        "top_left": (0, 0, middle_x, middle_y),
        "top_right": (middle_x, 0, width, middle_y),
        "bottom_right": (middle_x, middle_y, width, height),
        "bottom_left": (0, middle_y, middle_x, height),
    }

    parts = {name: source.crop(box) for name, box in boxes.items()}
    result = Image.new("RGB", source.size)

    shift_order = {
        "top_left": "top_right",
        "top_right": "bottom_right",
        "bottom_right": "bottom_left",
        "bottom_left": "top_left",
    }

    for src_name, dst_name in shift_order.items():
        dst_box = boxes[dst_name]
        dst_size = (dst_box[2] - dst_box[0], dst_box[3] - dst_box[1])
        part = parts[src_name]
        if part.size != dst_size:
            part = part.resize(dst_size, Image.Resampling.LANCZOS)
        result.paste(part, dst_box)

    return result


def build_histogram(image: Image.Image, output_dir: Path) -> str:
    """Строит PNG-график распределения RGB-цветов исходного изображения."""
    output_dir.mkdir(parents=True, exist_ok=True)
    red_hist, green_hist, blue_hist = [channel.histogram() for channel in image.convert("RGB").split()]

    canvas_width, canvas_height = 900, 560
    margin_left, margin_right = 70, 30
    margin_top, margin_bottom = 45, 70
    plot_width = canvas_width - margin_left - margin_right
    plot_height = canvas_height - margin_top - margin_bottom

    canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
    draw = ImageDraw.Draw(canvas)

    left = margin_left
    top = margin_top
    right = margin_left + plot_width
    bottom = margin_top + plot_height

    draw.rectangle((left, top, right, bottom), outline="black", width=2)
    draw.text((canvas_width // 2 - 175, 15), "RGB histogram of source image", fill="black")
    draw.text((canvas_width // 2 - 45, canvas_height - 35), "Intensity", fill="black")
    draw.text((10, canvas_height // 2), "Pixels", fill="black")

    max_value = max(max(red_hist), max(green_hist), max(blue_hist), 1)

    def points_for(hist: list[int]) -> list[tuple[int, int]]:
        points = []
        for intensity, value in enumerate(hist):
            x = left + round(intensity * plot_width / 255)
            y = bottom - round(value * plot_height / max_value)
            points.append((x, y))
        return points

    draw.line(points_for(red_hist), fill="red", width=2)
    draw.line(points_for(green_hist), fill="green", width=2)
    draw.line(points_for(blue_hist), fill="blue", width=2)

    for tick in range(0, 256, 32):
        x = left + round(tick * plot_width / 255)
        draw.line((x, bottom, x, bottom + 6), fill="black")
        draw.text((x - 10, bottom + 10), str(tick), fill="black")

    for i in range(6):
        value = round(max_value * i / 5)
        y = bottom - round(value * plot_height / max_value)
        draw.line((left - 6, y, left, y), fill="black")
        draw.text((8, y - 8), str(value), fill="black")

    filename = f"histogram_{uuid4().hex}.png"
    canvas.save(output_dir / filename)
    return filename


def save_image(image: Image.Image, output_dir: Path, prefix: str) -> str:
    """Сохраняет изображение в static/results и возвращает имя файла."""
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{prefix}_{uuid4().hex}.png"
    image.save(output_dir / filename)
    return filename
