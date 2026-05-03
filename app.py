from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename
from PIL import Image

from image_utils import allowed_file, apply_shift_clockwise, build_histogram, save_image
from simple_captcha import generate_captcha, validate_captcha

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
RESULT_DIR = BASE_DIR / "static" / "results"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "variant-14-lab-1-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():
    context = {}

    if request.method == "POST":
        if not validate_captcha(request.form.get("captcha"), session.get("captcha_answer")):
            flash("Капча введена неверно. Попробуйте еще раз.")
            return redirect(url_for("index"))

        uploaded_file = request.files.get("image")
        if uploaded_file is None or uploaded_file.filename == "":
            flash("Выберите файл изображения.")
            return redirect(url_for("index"))

        if not allowed_file(uploaded_file.filename):
            flash("Поддерживаются только PNG, JPG, JPEG, BMP и WEBP.")
            return redirect(url_for("index"))

        safe_name = secure_filename(uploaded_file.filename)
        extension = safe_name.rsplit(".", 1)[1].lower()
        upload_filename = f"source_{uuid4().hex}.{extension}"
        upload_path = UPLOAD_DIR / upload_filename
        uploaded_file.save(upload_path)

        try:
            source_image = Image.open(upload_path).convert("RGB")
            shifted_image = apply_shift_clockwise(source_image)
            result_filename = save_image(shifted_image, RESULT_DIR, "shifted")
            histogram_filename = build_histogram(source_image, RESULT_DIR)
        except Exception as error:  # noqa: BLE001
            flash(f"Не удалось обработать изображение: {error}")
            return redirect(url_for("index"))

        context = {
            "source_url": url_for("static", filename=f"uploads/{upload_filename}"),
            "result_url": url_for("static", filename=f"results/{result_filename}"),
            "histogram_url": url_for("static", filename=f"results/{histogram_filename}"),
        }

    captcha_question, captcha_answer = generate_captcha()
    session["captcha_answer"] = captcha_answer
    context["captcha_question"] = captcha_question
    return render_template("index.html", **context)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
