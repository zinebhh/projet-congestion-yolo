"""Modern, self-contained Flask entry point for the academic demo."""
import csv
from contextlib import closing, contextmanager
import io
import json
import os
import sqlite3
import time
import uuid
from datetime import datetime

import cv2
from flask import Flask, abort, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

from app.services.detection_service import DetectionService
from app.services.video_service import analyze_video
from app.services.report_service import generate_pdf

BASE = os.path.dirname(os.path.abspath(__file__))
IMAGE_EXT = {"jpg", "jpeg", "png", "bmp", "webp"}
VIDEO_EXT = {"mp4", "mov", "avi", "mkv", "webm"}


@contextmanager
def database(path):
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            yield connection


def create_app(test_config=None):
    app = Flask(__name__, template_folder="templates")
    app.config.update(SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "academic-demo-change-me"),
                      MAX_CONTENT_LENGTH=int(os.getenv("MAX_UPLOAD_MB", "300"))*1024*1024,
                      UPLOAD_DIR=os.getenv("UPLOAD_DIR", os.path.join(BASE, "instance", "uploads")),
                      OUTPUT_DIR=os.getenv("OUTPUT_DIR", os.path.join(BASE, "instance", "outputs")),
                      DATABASE=os.getenv("DATABASE_PATH", os.path.join(BASE, "instance", "analyses.sqlite3")))
    if test_config:
        app.config.update(test_config)
    for key in ("UPLOAD_DIR", "OUTPUT_DIR"):
        os.makedirs(app.config[key], exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(app.config["DATABASE"])), exist_ok=True)
    with database(app.config["DATABASE"]) as db:
        db.execute("CREATE TABLE IF NOT EXISTS analyses (id TEXT PRIMARY KEY, created TEXT, kind TEXT, filename TEXT, output TEXT, csv TEXT, stats TEXT)")
    app.extensions["detector"] = app.config.get("DETECTOR") or DetectionService()

    def save_analysis(kind, name, output, csv_name, stats):
        with database(app.config["DATABASE"]) as db:
            db.execute("INSERT INTO analyses VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (uuid.uuid4().hex, datetime.now().isoformat(timespec="seconds"), kind, name, output, csv_name, json.dumps(stats)))

    @app.get("/")
    def home():
        return redirect(url_for("dashboard"))

    @app.get("/dashboard")
    def dashboard():
        with database(app.config["DATABASE"]) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("SELECT * FROM analyses ORDER BY created DESC").fetchall()
        return render_template("modern_dashboard.html", rows=rows,
                               videos=sum(r["kind"] == "video" for r in rows),
                               images=sum(r["kind"] == "image" for r in rows))

    @app.route("/analyse-image", methods=["GET", "POST"])
    def analyse_image():
        result = None
        error = None
        if request.method == "POST":
            upload = request.files.get("image")
            name = secure_filename(upload.filename or "") if upload else ""
            if not upload or not name or "." not in name or name.rsplit(".", 1)[1].lower() not in IMAGE_EXT:
                error = "Choisissez un fichier image valide (JPG, PNG, BMP ou WebP)."
            else:
                ident = uuid.uuid4().hex
                source = os.path.join(app.config["UPLOAD_DIR"], ident + "_" + name)
                output_name = ident + ".jpg"
                dest = os.path.join(app.config["OUTPUT_DIR"], output_name)
                upload.save(source)
                frame = cv2.imread(source)
                if frame is None:
                    error = "Image illisible ou corrompue."
                else:
                    started = time.perf_counter()
                    detections = app.extensions["detector"].detect(frame)
                    annotated = app.extensions["detector"].annotate(frame, detections)
                    if not cv2.imwrite(dest, annotated):
                        raise RuntimeError("Impossible d'enregistrer l'image annotée.")
                    result = {"detections": detections, "count": len(detections),
                              "processing_fps": round(1/max(time.perf_counter()-started, 1e-9), 2),
                              "path": output_name, "source": name}
                    save_analysis("image", name, output_name, "", result)
        return render_template("modern_image.html", result=result, error=error)

    @app.route("/analyse-video", methods=["GET", "POST"])
    def analyse_video_route():
        stats = None
        error = None
        if request.method == "POST":
            upload = request.files.get("video")
            name = secure_filename(upload.filename or "") if upload else ""
            if not upload or not name or "." not in name or name.rsplit(".", 1)[1].lower() not in VIDEO_EXT:
                error = "Choisissez une vidéo valide (MP4, MOV, AVI, MKV ou WebM)."
            else:
                ident = uuid.uuid4().hex
                source = os.path.join(app.config["UPLOAD_DIR"], ident + "_" + name)
                output, report = ident + ".mp4", ident + ".csv"
                upload.save(source)
                try:
                    stats = analyze_video(source, os.path.join(app.config["OUTPUT_DIR"], output),
                                          os.path.join(app.config["OUTPUT_DIR"], report), app.extensions["detector"])
                    stats.update({"path": output, "csv": report, "source": name})
                    save_analysis("video", name, output, report, stats)
                except (ValueError, RuntimeError) as exc:
                    error = str(exc)
        return render_template("modern_video.html", stats=stats, error=error)

    @app.get("/outputs/<path:filename>")
    def output_file(filename):
        if secure_filename(filename) != filename:
            abort(404)
        return send_from_directory(app.config["OUTPUT_DIR"], filename)

    @app.get("/history")
    def history():
        return redirect(url_for("dashboard"))

    @app.get("/reports/<path:filename>")
    def reports(filename):
        if secure_filename(filename) != filename or not filename.lower().endswith(".csv"):
            abort(404)
        return send_from_directory(app.config["OUTPUT_DIR"], filename, as_attachment=True)

    @app.get("/analysis/<analysis_id>/report.pdf")
    def pdf_report(analysis_id):
        with database(app.config["DATABASE"]) as db:
            row = db.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
        if row is None:
            abort(404)
        stats = json.loads(row["stats"])
        filename = analysis_id + ".pdf"
        generate_pdf(os.path.join(app.config["OUTPUT_DIR"], filename), "Rapport d'analyse de trafic",
                     row["filename"], app.extensions["detector"].weights, stats, row["created"])
        return send_from_directory(app.config["OUTPUT_DIR"], filename, as_attachment=True)

    @app.errorhandler(413)
    def too_large(_error):
        return "Fichier trop volumineux. Réduisez la taille ou augmentez MAX_UPLOAD_MB.", 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
