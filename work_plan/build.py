"""Build the team work plan PDF from plan.html.

    python3 work_plan/build.py

Reuses the fonts and Chrome settings of interim_report/build.py.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "interim_report"))
from build import CHROME, font_css  # noqa: E402

SRC = ROOT / "work_plan" / "plan.html"
OUT = ROOT / "AIF_Work_Plan_Group1.pdf"


def main():
    html = SRC.read_text(encoding="utf-8").replace("<!--FONTS-->", font_css())
    with tempfile.TemporaryDirectory() as tmp:
        built = pathlib.Path(tmp) / "plan_built.html"
        built.write_text(html, encoding="utf-8")
        cmd = [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
               f"--print-to-pdf={OUT}", built.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0 or not OUT.exists():
            sys.exit(f"Chrome failed:\n{r.stderr}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
