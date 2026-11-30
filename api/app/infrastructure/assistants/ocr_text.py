import pytesseract

from ...application.ports.extract_invoice_data import ExtractInvoiceData
from ...domain.entities.image import Image


def read_images_text(extractor: ExtractInvoiceData, images: list[Image]) -> str:
    try:
        texts = []
        for image in images:
            data = extractor.extract_invoice_data(image)
            texts.append(data["text"])
    except (pytesseract.TesseractError, OSError) as e:
        return "Error: no se pudo leer la imagen (" + str(e) + ")"

    if len(texts) == 1:
        return texts[0]
    pages = []
    number = 1
    for text in texts:
        pages.append("--- Página/imagen " + str(number) + " ---\n" + text)
        number = number + 1
    return "\n\n".join(pages)


def build_attachments_block(extractor: ExtractInvoiceData, images: list[Image]) -> str:
    text = read_images_text(extractor, images)
    if not text:
        text = "(El OCR no ha encontrado texto en los archivos.)"
    return (
        "<adjuntos>\n"
        "El usuario ha adjuntado " + str(len(images)) + " imagen(es) o página(s) de PDF. "
        "Este es su texto extraído por OCR:\n"
        + text + "\n"
        "</adjuntos>"
    )
