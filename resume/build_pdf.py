"""Print resume.html (and the cover-letter template) to PDF with headless Chrome.
Run: python resume/build_pdf.py   Output: resume/Jeff-King-Resume.pdf, resume/cover-letter-template.pdf
Chrome needs a few seconds of virtual time so the Google Fonts load before printing."""
import shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe", "google-chrome", "chromium", "chrome"]
chrome = next((c for c in CANDIDATES if Path(c).exists() or shutil.which(c)), None)
if not chrome:
    sys.exit("Chrome not found")
for src, out in [("resume.html", "Jeff-King-Resume.pdf"), ("cover-letter.html", "cover-letter-template.pdf")]:
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=6000",
                    f"--print-to-pdf={HERE / out}", (HERE / src).as_uri()], check=True, capture_output=True)
    print("wrote", out)
