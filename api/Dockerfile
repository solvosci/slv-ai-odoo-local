FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# pydub necesita el binario ffmpeg para decodificar audio
# pytesseract necesita el binario tesseract (con idiomas español e inglés) para el OCR
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    tesseract-ocr tesseract-ocr-spa tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev
COPY app ./app

ENV PATH="/srv/.venv/bin:$PATH"
CMD ["fastapi", "run", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
