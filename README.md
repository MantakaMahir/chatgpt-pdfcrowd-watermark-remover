# ChatGPT PDFCrowd Watermark Remover

A small local web app for cleaning the bottom footer that appears on PDFs exported with **ChatGPT to PDF** / **PDFCrowd HTML to PDF API**.

It removes footer text like:

```text
Printed using ChatGPT to PDF, powered by PDFCrowd HTML to PDF API.
```

The app runs on your computer, opens in the browser, and gives you a cleaned PDF download. Files are not uploaded to any external service.

## Features

- Local browser interface for non-technical users
- Command-line mode for batch or repeat use
- Removes the PDFCrowd footer row and trailing page number text
- Uses PDF redactions through PyMuPDF instead of image-only masking
- Optional bottom-strip fallback when exact footer text is not found
- Windows `.bat` launcher included
- Keeps generated files in ignored local folders

## Good Use Cases

- Cleaning your own PDFs generated from ChatGPT notes
- Removing repeated PDFCrowd footer rows from study sheets or internal drafts
- Quickly producing a clean copy before printing or sharing personal documents

Only use this on PDFs you own or have permission to edit. Do not use it to remove copyright notices, ownership marks, or third-party branding where you do not have the right to do so.

## Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux

## Install

```bash
pip install -r requirements.txt
```

You can also install it as a local Python project:

```bash
pip install .
```

## Run The Web App

```bash
python pdf_watermark_remover.py
```

Then open:

```text
http://127.0.0.1:5000
```

Upload your PDF, click **Remove watermark**, and download the cleaned PDF.

## Windows One-Click Start

Double-click:

```text
run_pdf_cleaner.bat
```

The launcher checks dependencies, opens the browser, and starts the local server.

## Command-Line Usage

```bash
python pdf_watermark_remover.py "input.pdf"
```

This creates:

```text
input_cleaned.pdf
```

Choose a custom output path:

```bash
python pdf_watermark_remover.py "input.pdf" -o "cleaned.pdf"
```

Tune the fallback footer strip height:

```bash
python pdf_watermark_remover.py "input.pdf" --footer-height 60
```

Disable the fallback strip and remove only exact text matches:

```bash
python pdf_watermark_remover.py "input.pdf" --no-fallback
```

If installed with `pip install .`, you can also run:

```bash
pdf-footer-cleaner "input.pdf"
```

## How It Works

The script uses PyMuPDF to search each page for the known PDFCrowd footer text. When it finds a match, it creates a white PDF redaction over the full footer row, which also removes the page number at the far right. If no exact text match is found and fallback is enabled, it redacts a small configurable strip at the bottom of the page.

## Project Files

```text
pdf_watermark_remover.py  # Flask web app and CLI cleaner
run_pdf_cleaner.bat       # Windows launcher
requirements.txt          # Simple dependency install
pyproject.toml            # Installable package metadata
```

## Search Keywords

ChatGPT to PDF watermark remover, PDFCrowd watermark remover, PDFCrowd footer remover, remove printed using ChatGPT to PDF footer, Python PDF watermark remover, local PDF footer cleaner.

## License

MIT License. See `LICENSE`.
