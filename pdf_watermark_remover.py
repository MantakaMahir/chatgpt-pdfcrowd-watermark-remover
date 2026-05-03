from __future__ import annotations

import argparse
from pathlib import Path
import sys
from uuid import uuid4

import fitz
from flask import Flask, render_template_string, request, send_from_directory, url_for
from werkzeug.utils import secure_filename


DEFAULT_WATERMARK_TEXT = "Printed using ChatGPT to PDF, powered by PDFCrowd HTML to PDF API."
DEFAULT_FOOTER_HEIGHT = 55.0
DEFAULT_PADDING = 3.0
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
CLEANED_DIR = BASE_DIR / "cleaned"
ALLOWED_EXTENSIONS = {"pdf"}


PAGE_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PDF Footer Cleaner</title>
  <link rel="icon" href="data:,">
  <style>
    :root {
      color-scheme: light;
      --ink: #182016;
      --muted: #69715f;
      --paper: #f6f0e3;
      --panel: #fffaf0;
      --line: #ddd1b8;
      --green: #245c45;
      --green-deep: #143729;
      --gold: #d5a33a;
      --red: #9e3c2f;
      --shadow: 0 24px 70px rgba(38, 48, 29, 0.16);
    }

    * {
      box-sizing: border-box;
    }

    body {
      min-height: 100vh;
      margin: 0;
      background:
        radial-gradient(circle at top left, rgba(213, 163, 58, 0.28), transparent 34rem),
        linear-gradient(135deg, #f8f1de 0%, #efe5cf 46%, #e8dcc3 100%);
      color: var(--ink);
      font-family: Candara, "Trebuchet MS", sans-serif;
    }

    .shell {
      width: min(1180px, calc(100% - 32px));
      min-height: 100vh;
      margin: 0 auto;
      display: grid;
      place-items: center;
      padding: 36px 0;
    }

    .card {
      width: 100%;
      display: grid;
      grid-template-columns: minmax(390px, 0.92fr) minmax(520px, 1.08fr);
      overflow: hidden;
      border: 1px solid rgba(95, 76, 42, 0.2);
      border-radius: 34px;
      background: rgba(255, 250, 240, 0.88);
      box-shadow: var(--shadow);
      backdrop-filter: blur(16px);
    }

    .hero {
      position: relative;
      min-height: 620px;
      padding: 42px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      isolation: isolate;
      background:
        linear-gradient(160deg, rgba(20, 55, 41, 0.95), rgba(36, 92, 69, 0.9)),
        repeating-linear-gradient(90deg, transparent 0 24px, rgba(255,255,255,0.04) 24px 25px);
      color: #fff8e7;
    }

    .hero::after {
      content: "";
      position: absolute;
      right: -68px;
      bottom: -74px;
      width: 230px;
      height: 230px;
      border: 26px solid rgba(213, 163, 58, 0.48);
      border-radius: 50%;
      pointer-events: none;
      z-index: 0;
    }

    .hero > * {
      position: relative;
      z-index: 1;
    }

    .eyebrow {
      display: inline-flex;
      gap: 8px;
      align-items: center;
      margin: 0 0 34px;
      padding: 8px 12px;
      border: 1px solid rgba(255, 248, 231, 0.28);
      border-radius: 999px;
      color: #f6df9f;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }

    h1 {
      margin: 0;
      max-width: 11ch;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(3.8rem, 6vw, 5.1rem);
      line-height: 0.9;
      letter-spacing: -0.055em;
    }

    .hero p {
      max-width: 29rem;
      margin: 26px 0 0;
      color: rgba(255, 248, 231, 0.8);
      font-size: 1.03rem;
      line-height: 1.7;
    }

    .steps {
      display: grid;
      gap: 12px;
      margin-top: auto;
      padding-top: 34px;
      position: relative;
      z-index: 1;
    }

    .step {
      display: flex;
      justify-content: space-between;
      gap: 20px;
      padding: 13px 0;
      border-top: 1px solid rgba(255, 248, 231, 0.16);
      color: rgba(255, 248, 231, 0.86);
      font-size: 0.95rem;
    }

    .step strong {
      color: #f6df9f;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 1.16rem;
    }

    .workbench {
      padding: clamp(28px, 4vw, 50px);
      min-width: 0;
    }

    .status {
      margin: 0 0 18px;
      padding: 14px 16px;
      border: 1px solid var(--line);
      border-radius: 18px;
      background: color-mix(in srgb, #fffdf7 82%, var(--green) 18%);
      color: var(--green-deep);
      line-height: 1.45;
    }

    .status.error {
      border-color: color-mix(in srgb, var(--red) 38%, var(--line));
      background: color-mix(in srgb, #fffdf7 84%, var(--red) 16%);
      color: var(--red);
    }

    form {
      display: grid;
      gap: 20px;
    }

    label {
      display: grid;
      gap: 8px;
      color: var(--green-deep);
      font-size: 0.82rem;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    input[type="file"],
    input[type="number"],
    textarea {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 18px;
      background: #fffdf7;
      color: var(--ink);
      font: inherit;
      font-size: 1rem;
    }

    input[type="file"] {
      padding: 22px;
      border-style: dashed;
      background: linear-gradient(135deg, rgba(213, 163, 58, 0.12), rgba(36, 92, 69, 0.06));
    }

    input[type="number"],
    textarea {
      padding: 14px 16px;
    }

    textarea {
      min-height: 78px;
      line-height: 1.45;
      resize: vertical;
    }

    input:focus,
    textarea:focus {
      outline: 3px solid rgba(213, 163, 58, 0.32);
      border-color: var(--gold);
    }

    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }

    .check {
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--muted);
      font-size: 0.95rem;
      font-weight: 700;
      letter-spacing: normal;
      text-transform: none;
    }

    .check input {
      width: 18px;
      height: 18px;
      accent-color: var(--green);
    }

    button,
    .download {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 54px;
      border: 0;
      border-radius: 18px;
      background: var(--green);
      color: #fff8e7;
      font: inherit;
      font-size: 1rem;
      font-weight: 900;
      letter-spacing: 0.03em;
      text-decoration: none;
      cursor: pointer;
      box-shadow: 0 12px 28px rgba(36, 92, 69, 0.22);
    }

    button:hover,
    .download:hover {
      background: var(--green-deep);
      transform: translateY(-1px);
    }

    .download {
      width: 100%;
      margin-top: 8px;
      background: #c98f20;
      color: #1e1608;
    }

    .hint {
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 0.9rem;
      line-height: 1.55;
    }

    @media (max-width: 820px) {
      .card {
        grid-template-columns: 1fr;
        border-radius: 24px;
      }

      .hero {
        min-height: auto;
        padding: 30px;
      }

      h1 {
        font-size: clamp(3.2rem, 18vw, 4.5rem);
      }

      .steps {
        margin-top: 34px;
        padding-top: 0;
      }

      .hero::after {
        right: -96px;
        bottom: -96px;
        width: 190px;
        height: 190px;
        border-width: 22px;
        opacity: 0.62;
      }

      .row {
        grid-template-columns: 1fr;
      }
    }

    @media (max-width: 980px) and (min-width: 821px) {
      .card {
        grid-template-columns: minmax(320px, 0.8fr) minmax(440px, 1.2fr);
      }

      .hero {
        padding: 34px;
      }

      h1 {
        font-size: clamp(3.2rem, 5.8vw, 4.2rem);
      }
    }
  </style>
</head>
<body>
  <main class="shell">
    <section class="card" aria-label="PDF footer cleaner">
      <div class="hero">
        <p class="eyebrow">Local PDF tool</p>
        <h1>Clean the footer.</h1>
        <p>Upload the PDF made by ChatGPT to PDF / PDFCrowd. The app removes the bottom watermark row and gives you a clean copy to download.</p>
        <div class="steps" aria-label="How it works">
          <div class="step"><span>Upload PDF</span><strong>01</strong></div>
          <div class="step"><span>Redact footer row</span><strong>02</strong></div>
          <div class="step"><span>Download clean copy</span><strong>03</strong></div>
        </div>
      </div>

      <div class="workbench">
        {% if message %}
          <div class="status {{ 'error' if error else '' }}">{{ message }}</div>
        {% endif %}

        {% if download_url %}
          <a class="download" href="{{ download_url }}">Download cleaned PDF</a>
        {% endif %}

        <form method="post" enctype="multipart/form-data">
          <label>
            PDF file
            <input type="file" name="pdf" accept="application/pdf,.pdf" required>
          </label>

          <label>
            Watermark text to remove
            <textarea name="watermark_text">{{ watermark_text }}</textarea>
          </label>

          <div class="row">
            <label>
              Fallback footer height
              <input type="number" name="footer_height" min="10" max="200" step="1" value="{{ footer_height }}">
            </label>
            <label class="check">
              <input type="checkbox" name="fallback" checked>
              Use bottom-strip fallback
            </label>
          </div>

          <button type="submit">Remove watermark</button>
          <p class="hint">Files stay on this computer. The cleaned PDF is saved in the local <strong>cleaned</strong> folder.</p>
        </form>
      </div>
    </section>
  </main>
</body>
</html>
"""


def default_output_path(input_path: str | Path) -> Path:
    path = Path(input_path)
    return path.with_name(f"{path.stem}_cleaned{path.suffix}")


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def remove_footer_watermark(
    input_pdf: str | Path,
    output_pdf: str | Path,
    watermark_text: str = DEFAULT_WATERMARK_TEXT,
    footer_height: float = DEFAULT_FOOTER_HEIGHT,
    padding: float = DEFAULT_PADDING,
    fallback_to_footer_strip: bool = True,
) -> tuple[int, int]:
    """Remove a repeated bottom PDF footer watermark.

    Returns a tuple of (pages_changed, total_pages).
    """
    input_path = Path(input_pdf)
    output_path = Path(output_pdf)

    if not input_path.exists():
        raise FileNotFoundError(f"Input PDF not found: {input_path}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Output PDF must be different from the input PDF.")
    if footer_height <= 0:
        raise ValueError("Footer height must be greater than 0.")
    if padding < 0:
        raise ValueError("Padding cannot be negative.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pages_changed = 0
    with fitz.open(input_path) as doc:
        total_pages = len(doc)
        for page in doc:
            page_rect = page.rect
            redactions_added = 0

            if watermark_text.strip():
                for match in page.search_for(watermark_text.strip()):
                    # Redact the full footer row so trailing page numbers are removed too.
                    line_rect = fitz.Rect(
                        page_rect.x0,
                        max(page_rect.y0, match.y0 - padding),
                        page_rect.x1,
                        min(page_rect.y1, match.y1 + padding),
                    )
                    page.add_redact_annot(line_rect, fill=(1, 1, 1), cross_out=False)
                    redactions_added += 1

            if redactions_added == 0 and fallback_to_footer_strip:
                footer_rect = fitz.Rect(
                    page_rect.x0,
                    max(page_rect.y0, page_rect.y1 - footer_height),
                    page_rect.x1,
                    page_rect.y1,
                )
                page.add_redact_annot(footer_rect, fill=(1, 1, 1), cross_out=False)
                redactions_added += 1

            if redactions_added:
                page.apply_redactions()
                pages_changed += 1

        doc.save(output_path, garbage=4, deflate=True, clean=True)

    return pages_changed, total_pages


def render_page(message: str = "", error: bool = False, download_filename: str = "") -> str:
    download_url = url_for("download_file", filename=download_filename) if download_filename else ""
    return render_template_string(
        PAGE_TEMPLATE,
        message=message,
        error=error,
        download_url=download_url,
        watermark_text=DEFAULT_WATERMARK_TEXT,
        footer_height=int(DEFAULT_FOOTER_HEIGHT),
    )


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
    UPLOAD_DIR.mkdir(exist_ok=True)
    CLEANED_DIR.mkdir(exist_ok=True)

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "GET":
            return render_page()

        uploaded_file = request.files.get("pdf")
        if uploaded_file is None or uploaded_file.filename == "":
            return render_page("Choose a PDF file first.", error=True), 400
        if not allowed_file(uploaded_file.filename):
            return render_page("Only PDF files are supported.", error=True), 400

        safe_name = secure_filename(uploaded_file.filename) or "document.pdf"
        job_id = uuid4().hex[:12]
        input_path = UPLOAD_DIR / f"{job_id}_{safe_name}"
        output_name = f"{job_id}_{Path(safe_name).stem}_cleaned.pdf"
        output_path = CLEANED_DIR / output_name

        try:
            footer_height = float(request.form.get("footer_height", DEFAULT_FOOTER_HEIGHT))
            watermark_text = request.form.get("watermark_text", DEFAULT_WATERMARK_TEXT)
            fallback = "fallback" in request.form
            uploaded_file.save(input_path)
            pages_changed, total_pages = remove_footer_watermark(
                input_pdf=input_path,
                output_pdf=output_path,
                watermark_text=watermark_text,
                footer_height=footer_height,
                fallback_to_footer_strip=fallback,
            )
        except Exception as exc:
            input_path.unlink(missing_ok=True)
            output_path.unlink(missing_ok=True)
            return render_page(f"Could not clean the PDF: {exc}", error=True), 500

        input_path.unlink(missing_ok=True)

        message = f"Cleaned {pages_changed}/{total_pages} pages. Your download is ready."
        return render_page(message=message, download_filename=output_name)

    @app.route("/download/<path:filename>")
    def download_file(filename: str):
        return send_from_directory(CLEANED_DIR, filename, as_attachment=True)

    return app


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Remove the PDFCrowd footer watermark from a PDF.")
    parser.add_argument("input_pdf", nargs="?", help="PDF file to clean. If omitted, the web app starts.")
    parser.add_argument("-o", "--output", help="Output PDF path. Defaults to '<input>_cleaned.pdf'.")
    parser.add_argument("--watermark-text", default=DEFAULT_WATERMARK_TEXT, help="Footer text to search and redact.")
    parser.add_argument("--footer-height", type=float, default=DEFAULT_FOOTER_HEIGHT, help="Bottom strip height for fallback redaction, in PDF points.")
    parser.add_argument("--no-fallback", action="store_true", help="Do not redact the bottom strip if watermark text is not found.")
    parser.add_argument("--web", action="store_true", help="Start the local web interface.")
    parser.add_argument("--host", default="127.0.0.1", help="Host for the web interface.")
    parser.add_argument("--port", type=int, default=5000, help="Port for the web interface.")
    return parser.parse_args(argv)


def run_cli(args: argparse.Namespace) -> int:
    output_pdf = args.output or str(default_output_path(args.input_pdf))
    try:
        pages_changed, total_pages = remove_footer_watermark(
            input_pdf=args.input_pdf,
            output_pdf=output_pdf,
            watermark_text=args.watermark_text,
            footer_height=args.footer_height,
            fallback_to_footer_strip=not args.no_fallback,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Cleaned {pages_changed}/{total_pages} pages.")
    print(f"Saved: {output_pdf}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])

    if args.web or not args.input_pdf:
        print(f"Starting web interface at http://{args.host}:{args.port}")
        create_app().run(host=args.host, port=args.port, debug=False)
        return 0

    return run_cli(args)


if __name__ == "__main__":
    raise SystemExit(main())
