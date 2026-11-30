import base64
import io

import pypdfium2 as pdfium

MAX_PDF_PAGES = 5
RENDER_SCALE = 1.5


class InvalidPdf(ValueError):
    pass


def pdf_to_page_images(data_b64: str, name: str | None = None) -> list[dict]:
    try:
        raw = base64.b64decode(data_b64)
        pdf = pdfium.PdfDocument(raw)
    except (pdfium.PdfiumError, ValueError) as e:
        raise InvalidPdf("No se pudo leer el PDF") from e
    try:
        base_name = name
        if not base_name:
            base_name = "document"

        page_count = len(pdf)
        if page_count > MAX_PDF_PAGES:
            page_count = MAX_PDF_PAGES

        pages = []
        for index in range(page_count):
            buffer = io.BytesIO()
            bitmap = pdf[index].render(scale=RENDER_SCALE)
            bitmap.to_pil().save(buffer, format="PNG")
            encoded = base64.b64encode(buffer.getvalue()).decode()
            pages.append({
                "type": "image/png",
                "data": encoded,
                "name": base_name + " - p" + str(index + 1),
            })
        return pages
    finally:
        pdf.close()
