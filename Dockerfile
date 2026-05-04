FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        libxml2 \
        libxslt1.1 \
        libjpeg62-turbo \
        zlib1g \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
RUN pip install --upgrade pip \
 && pip install \
        "python-pptx>=0.6.21" \
        "Pillow>=10.0.0" \
        "numpy>=1.24.0" \
        "click>=8.1.0" \
        "fastapi>=0.110" \
        "uvicorn[standard]>=0.27" \
        "python-multipart>=0.0.9"

COPY src ./src
COPY mvp ./mvp

ENV PYTHONPATH=/app \
    PORT=8000

EXPOSE 8000

CMD ["sh", "-c", "uvicorn mvp.web_server:app --host 0.0.0.0 --port ${PORT}"]
