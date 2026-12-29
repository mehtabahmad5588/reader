"""Applies the Step 4 Part 1 fixes to an existing ocr-service folder. Safe to run twice.

    python apply_fix.py
"""
from pathlib import Path

PATCHES = [
    ("app/config.py",
     "    use_doc_orientation: bool = False\n    device: Optional[str] = None\n",
     "    use_doc_orientation: bool = False\n    device: Optional[str] = None\n"
     "    enable_mkldnn: bool = False\n    cpu_threads: Optional[int] = None\n"),
    ("app/config.py",
     '            device=os.environ.get("OCR_SERVICE_DEVICE") or None,\n',
     '            device=os.environ.get("OCR_SERVICE_DEVICE") or None,\n'
     '            enable_mkldnn=_bool("OCR_SERVICE_ENABLE_MKLDNN", False),\n'
     '            cpu_threads=_int("OCR_SERVICE_CPU_THREADS", 0) or None,\n'),
    ("app/engine.py",
     "                    text_rec_score_thresh=self._settings.min_line_score,\n                )\n",
     "                    text_rec_score_thresh=self._settings.min_line_score,\n"
     "                    # oneDNN crashes some Paddle 3.x CPU builds on Windows, so it is opt-in.\n"
     "                    enable_mkldnn=self._settings.enable_mkldnn,\n                )\n"
     "                if self._settings.cpu_threads:\n"
     "                    options[\"cpu_threads\"] = self._settings.cpu_threads\n"),
    (".env.example",
     "# Leave unset for CPU. Example for GPU builds: gpu:0\n# OCR_SERVICE_DEVICE=cpu\n",
     "# Leave unset for CPU. Example for GPU builds: gpu:0\n# OCR_SERVICE_DEVICE=cpu\n\n"
     "# oneDNN (MKLDNN) acceleration. Off by default: it crashes some Paddle 3.x CPU builds on Windows.\n"
     "OCR_SERVICE_ENABLE_MKLDNN=false\n# OCR_SERVICE_CPU_THREADS=8\n"),
    ("tools/make_samples.py",
     "def pick_font(explicit: Optional[str], text: str) -> Optional[str]:",
     'def glyphs_to_check(lines_text: List[str], rtl: bool) -> str:\n'
     '    """Without Raqm, Arabic-script text is reshaped into presentation forms; the font needs those glyphs."""\n'
     '    if not rtl or features.check("raqm"):\n'
     '        return "".join(lines_text)\n'
     '    from arabic_reshaper import reshape\n\n'
     '    return "".join(reshape(line) for line in lines_text)\n\n\n'
     'def pick_font(explicit: Optional[str], text: str) -> Optional[str]:'),
    ("tools/make_samples.py",
     '        needed = "".join("".join(page) for page in pages)\n',
     '        needed = glyphs_to_check([line for page in pages for line in page], language in RTL_LANGUAGES)\n'),
    ("tools/validate_ocr.py",
     "def main() -> None:\n",
     'def write_html_report(rows: List[Dict], path: Path, samples: Path) -> None:\n'
     '    """Browser-readable report: the page image next to expected and recognised text, in the right direction."""\n'
     '    import html\n\n'
     '    cells = []\n'
     '    for row in rows:\n'
     '        direction = "rtl" if row["language"] in ("ur", "ps") else ("auto" if row["language"] == "mixed" else "ltr")\n'
     '        image_uri = (samples / row["language"] / row["image"]).resolve().as_uri()\n'
     '        cells.append(\n'
     '            f"<tr><td><b>{html.escape(row[\'language\'])}</b><br>{html.escape(row[\'image\'])}"\n'
     '            f"<br>{html.escape(row[\'preprocess\'])}<br>CER {row[\'cer\']}<br>letters {row[\'special_letter_recall\']}</td>"\n'
     '            f"<td><img src=\'{image_uri}\' width=\'420\'></td>"\n'
     '            f"<td><pre dir=\'{direction}\'>{html.escape(row[\'expected\'])}</pre></td>"\n'
     '            f"<td><pre dir=\'{direction}\'>{html.escape(row[\'recognised\'])}</pre></td></tr>"\n'
     '        )\n'
     '    path.write_text(\n'
     '        "<!doctype html><meta charset=\'utf-8\'><title>OCR validation</title>"\n'
     '        "<style>body{font-family:\'Segoe UI\',Tahoma,Arial,sans-serif}"\n'
     '        "td{vertical-align:top;border-top:1px solid #ccc;padding:8px}"\n'
     '        "pre{font:20px/1.6 \'Segoe UI\',Tahoma,Arial,sans-serif;white-space:pre-wrap;margin:0}</style>"\n'
     '        "<table><tr><th>page</th><th>image</th><th>expected</th><th>recognised</th></tr>"\n'
     '        + "".join(cells) + "</table>",\n'
     '        encoding="utf-8",\n'
     '    )\n\n\n'
     'def main() -> None:\n'),
    ("tools/validate_ocr.py",
     '    print(f"\\nFull report: {report}")\n',
     '    html_report = report.with_suffix(".html")\n'
     '    write_html_report(rows, html_report, Path(args.samples))\n'
     '    print(f"\\nFull report: {report}\\nReadable report (open it in a browser): {html_report}")\n'),
]

for name, old, new in PATCHES:
    path = Path(name)
    text = path.read_text(encoding="utf-8")
    if new in text:
        print(f"already applied: {name}")
        continue
    if text.count(old) != 1:
        raise SystemExit(f"Cannot patch {name}: expected text not found. Send me that file.")
    path.write_text(text.replace(old, new), encoding="utf-8")
    print(f"patched:         {name}")