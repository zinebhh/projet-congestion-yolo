"""Dependency-free single-page PDF report generation for real analysis data."""
import os


def generate_pdf(path, title, source_name, model_name, stats, analysis_date):
    lines = [title, f"Date: {analysis_date}", f"Fichier: {source_name}", f"Modele: {model_name}"]
    for key in ("count", "frames_processed", "source_frames", "source_fps", "resolution", "processing_fps",
                "average_detections_per_frame", "maximum_vehicle_count", "congestion", "total_unique_vehicles", "tracking_enabled"):
        if key in stats and stats[key] is not None:
            lines.append(f"{key.replace('_', ' ').capitalize()}: {stats[key]}")
    lines.extend(["Methode: baseline YOLOv8 COCO et heuristique de congestion configurable.",
                  "Limites: etat dependant du cadrage; aucune vitesse reelle sans calibration."])
    escaped = [line.encode("latin-1", "replace").decode("latin-1").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
    commands = ["BT /F1 11 Tf 50 790 Td 14 TL"]
    for i, line in enumerate(escaped):
        if i:
            commands.append("T*")
        commands.append(f"({line}) Tj")
    stream = " ".join(commands).encode("latin-1")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"]
    pdf, offsets = bytearray(b"%PDF-1.4\n"), [0]
    for i, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as output:
        output.write(pdf)
    return path
