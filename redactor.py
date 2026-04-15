import config
import pymupdf
from typing import List, Dict


def azure_inches_to_pymupdf(rect_inches: tuple, page_height_pts: float) -> pymupdf.Rect:
    """
    Convert Azure DI inches (bottom-left origin) to PyMuPDF points (top-left origin).
    """
    x0 = rect_inches[0] * 72
    y0 = page_height_pts - (rect_inches[3] * 72)  # top of rect in PyMuPDF space
    x1 = rect_inches[2] * 72
    y1 = page_height_pts - (rect_inches[1] * 72)  # bottom of rect in PyMuPDF space
    return pymupdf.Rect(x0, y0, x1, y1)


def redact(input_pdf: str, redaction_map: List[Dict], page_dimensions: List[Dict], output_pdf: str):
    """
    Apply redactions to PDF using PyMuPDF.
    """
    doc = pymupdf.open(input_pdf)

    for item in redaction_map:
        page_num = item["page"] - 1  # 0-indexed
        page = doc[page_num]

        page_dim = next(pd for pd in page_dimensions if pd["page"] == item["page"])
        page_height_pts = page_dim["height"] * 72

        rect = azure_inches_to_pymupdf(item["rect_inches"], page_height_pts)
        page.add_redact_annot(rect, fill=config.REDACTION_FILL_COLOR)

    if not config.STAGE_ONLY:
        for page in doc:
            page.apply_redactions()

    doc.save(output_pdf)
    doc.close()