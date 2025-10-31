# Dockerfile para API Conversor Audio a Texto
FROM python:3.11-slim

# Información del contenedor
LABEL maintainer="comunsoftia.com"
LABEL description="API REST para convertir audio a texto con GPT integration"

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PORT=8000
ENV DEBIAN_FRONTEND=noninteractive

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    curl \
    gcc \
    g++ \
    build-essential \
    portaudio19-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements primero (para aprovechar cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir --timeout=300 -r requirements.txt

# Descargar recursos de NLTK
RUN python -c "import nltk; nltk.download('punkt', quiet=True)"

# Copiar código de la aplicación
COPY api_server.py .
COPY audio_to_text.py .

# Crear directorio de logs
RUN mkdir -p /app/logs

# Exponer puerto
EXPOSE $PORT

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:$PORT/health || exit 1

# Comando por defecto
CMD ["python", "-m", "uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]