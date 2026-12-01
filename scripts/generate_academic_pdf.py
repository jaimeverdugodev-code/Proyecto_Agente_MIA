"""Genera PDF simple de la documentación académica usando fpdf2 + Arial Unicode."""

from pathlib import Path
import re

from fpdf import FPDF


def main() -> None:
    src = Path(__file__).resolve().parents[1] / "docs" / "documentacion_academica.md"
    dst = Path(__file__).resolve().parents[1] / "docs" / "documentacion_academica.pdf"
    text = src.read_text(encoding="utf-8")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(15, 15, 15)
    font_path = Path(r"C:\Windows\Fonts\arial.ttf")
    font_bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    if font_path.exists():
        pdf.add_font("ArialUnicode", "", str(font_path))
        if font_bold.exists():
            pdf.add_font("ArialUnicode", "B", str(font_bold))
        else:
            pdf.add_font("ArialUnicode", "B", str(font_path))
        base_font = "ArialUnicode"
    else:
        base_font = "Helvetica"

    pdf.add_page()
    pdf.set_font(base_font, "", 11)
    epw = pdf.w - pdf.l_margin - pdf.r_margin

    for raw in text.splitlines():
        line = raw.rstrip("\n")
        if not line.strip():
            pdf.ln(3)
            continue
        # clean markdown markers for simple rendering
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"`([^`]*)`", r"\1", line)
        line = line.replace("\t", "    ")
        try:
            if line.startswith("# "):
                pdf.set_font(base_font, "B", 16)
                pdf.multi_cell(epw, 8, line[2:].strip())
                pdf.set_font(base_font, "", 11)
            elif line.startswith("## "):
                pdf.set_font(base_font, "B", 13)
                pdf.multi_cell(epw, 7, line[3:].strip())
                pdf.set_font(base_font, "", 11)
            elif line.startswith("### "):
                pdf.set_font(base_font, "B", 11)
                pdf.multi_cell(epw, 6, line[4:].strip())
                pdf.set_font(base_font, "", 11)
            elif line.startswith("|"):
                pdf.set_font(base_font, "", 8.5)
                pdf.multi_cell(epw, 5, line[:180])
                pdf.set_font(base_font, "", 11)
            elif line.startswith("- "):
                pdf.multi_cell(epw, 6, "- " + line[2:].strip())
            elif line.startswith("> "):
                pdf.set_font(base_font, "", 10)
                pdf.multi_cell(epw, 6, line[2:].strip())
                pdf.set_font(base_font, "", 11)
            else:
                pdf.multi_cell(epw, 6, line)
        except Exception:
            safe = line.encode("ascii", "replace").decode("ascii")
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(epw, 6, safe[:180])
            pdf.set_font(base_font, "", 11)

    pdf.output(str(dst))
    print(f"PDF_OK {dst} {dst.stat().st_size}bytes")


if __name__ == "__main__":
    main()
