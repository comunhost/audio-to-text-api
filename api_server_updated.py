#!/usr/bin/env python3
"""
API Server para Conversor de Audio a Texto
==========================================

Servidor FastAPI que expone el convertidor de audio como API REST
para integración con GPT de OpenAI.

Autor: Audio to Text API
Fecha: 2025
"""

import os
import tempfile
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
import uvicorn
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydub import AudioSegment
import logging

# Importar nuestro convertidor
from audio_to_text import AudioToTextConverter

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="Conversor de Audio a Texto API",
    description="API REST para convertir archivos de audio a texto transcrito con formateo profesional",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS para permitir requests desde cualquier origen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuración global
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
SUPPORTED_FORMATS = ["ogg", "mp3", "wav", "m4a", "aac", "flac", "wma"]
SUPPORTED_LANGUAGES = {
    "es": "Español",
    "en": "English", 
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
    "pt": "Português",
    "ca": "Català",
    "eu": "Euskera",
    "gl": "Galego"
}

# Instancia global del convertidor
converter = AudioToTextConverter(engine="google")

@app.get("/")
async def root():
    """Endpoint raíz con información de la API."""
    return {
        "message": "API Conversor de Audio a Texto",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "transcribe": "POST /transcribe - Transcribir audio a texto",
            "formats": "GET /formats - Formatos soportados", 
            "languages": "GET /languages - Idiomas soportados",
            "health": "GET /health - Estado del servicio"
        }
    }

@app.get("/health")
async def health_check():
    """Verificar estado del servicio."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "converter_ready": True
    }

@app.get("/formats")
async def get_supported_formats():
    """Obtener lista de formatos de audio soportados."""
    return {
        "supported_formats": SUPPORTED_FORMATS,
        "whatsapp_optimized": True,
        "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024),
        "description": "Formatos de audio compatibles con el convertidor"
    }

@app.get("/languages") 
async def get_supported_languages():
    """Obtener lista de idiomas soportados."""
    languages = [
        {"code": code, "name": name} 
        for code, name in SUPPORTED_LANGUAGES.items()
    ]
    return {
        "languages": languages,
        "default": "es",
        "description": "Idiomas disponibles para transcripción"
    }

def validate_audio_file(file: UploadFile) -> Dict[str, Any]:
    """Validar archivo de audio subido."""
    errors = []
    
    # Verificar tamaño
    if hasattr(file.file, 'seek') and hasattr(file.file, 'tell'):
        file.file.seek(0, 2)  # Ir al final
        size = file.file.tell()
        file.file.seek(0)  # Volver al inicio
        
        if size > MAX_FILE_SIZE:
            errors.append(f"Archivo muy grande. Máximo: {MAX_FILE_SIZE // (1024*1024)}MB")
    
    # Verificar formato
    file_ext = Path(file.filename).suffix.lower().lstrip('.')
    if file_ext not in SUPPORTED_FORMATS:
        errors.append(f"Formato no soportado: {file_ext}. Soportados: {', '.join(SUPPORTED_FORMATS)}")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "format": file_ext,
        "filename": file.filename
    }

def get_audio_metadata(file_path: str) -> Dict[str, Any]:
    """Obtener metadatos del archivo de audio."""
    try:
        audio = AudioSegment.from_file(file_path)
        return {
            "duration": len(audio) / 1000.0,  # Duración en segundos
            "channels": audio.channels,
            "sample_rate": audio.frame_rate,
            "format": Path(file_path).suffix.lower().lstrip('.')
        }
    except Exception as e:
        logger.warning(f"No se pudieron obtener metadatos: {e}")
        return {}


@app.get("/see")
async def get_gpt_schema():
    """Schema para GPT Builder de OpenAI (endpoint oculto)."""
    try:
        with open("gpt_schema.json", "r", encoding="utf-8") as f:
            schema = json.load(f)
        return schema
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error loading schema: {str(e)}"}
        )

@app.post("/transcribe")
async def transcribe_audio(
    audio_file: UploadFile = File(..., description="Archivo de audio a transcribir"),
    language: str = Form("es", description="Código de idioma (es, en, fr, etc.)"),
    engine: str = Form("google", description="Motor de reconocimiento"),
    format_output: bool = Form(True, description="Aplicar formateo profesional")
):
    """
    Transcribir archivo de audio a texto.
    
    Soporta múltiples formatos de audio y aplica formateo profesional
    automático para obtener texto limpio y bien estructurado.
    """
    start_time = time.time()
    
    try:
        # Validar archivo
        validation = validate_audio_file(audio_file)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Archivo inválido",
                    "errors": validation["errors"],
                    "error_code": "INVALID_FILE"
                }
            )
        
        # Validar idioma
        if language not in SUPPORTED_LANGUAGES:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": f"Idioma no soportado: {language}",
                    "supported_languages": list(SUPPORTED_LANGUAGES.keys()),
                    "error_code": "INVALID_LANGUAGE"
                }
            )
        
        # Validar motor
        if engine not in ["google", "sphinx"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": f"Motor no soportado: {engine}",
                    "supported_engines": ["google", "sphinx"],
                    "error_code": "INVALID_ENGINE"
                }
            )
        
        # Crear archivo temporal
        with tempfile.NamedTemporaryFile(
            delete=False, 
            suffix=f".{validation['format']}"
        ) as temp_file:
            # Guardar archivo subido
            content = await audio_file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Obtener metadatos del audio
            metadata = get_audio_metadata(temp_file_path)
            file_size = len(content)
            
            logger.info(f"Procesando archivo: {audio_file.filename} ({file_size} bytes)")
            
            # Configurar convertidor si es necesario
            global converter
            if converter.engine != engine:
                converter = AudioToTextConverter(engine=engine)
            
            # Transcribir audio
            transcription = converter.convert_audio_to_text(
                temp_file_path, 
                language=language
            )
            
            if transcription is None:
                raise HTTPException(
                    status_code=500,
                    detail={
                        "error": "No se pudo transcribir el audio",
                        "error_code": "TRANSCRIPTION_FAILED"
                    }
                )
            
            # Aplicar formateo si se solicita
            if not format_output:
                # Usar transcripción sin formatear (necesitaríamos modificar el convertidor)
                pass
            
            processing_time = time.time() - start_time
            
            # Preparar respuesta
            response_data = {
                "success": True,
                "transcription": transcription,
                "metadata": {
                    **metadata,
                    "file_size": file_size,
                    "language": language,
                    "engine": engine,
                    "character_count": len(transcription),
                    "processing_time": round(processing_time, 2),
                    "filename": audio_file.filename,
                    "formatted": format_output
                }
            }
            
            logger.info(f"Transcripción completada en {processing_time:.2f}s")
            return response_data
            
        finally:
            # Limpiar archivo temporal
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": f"Error interno del servidor: {str(e)}",
                "error_code": "INTERNAL_ERROR"
            }
        )

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Manejador global de excepciones."""
    logger.error(f"Error no manejado: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Error interno del servidor",
            "error_code": "INTERNAL_ERROR"
        }
    )

def start_server(host: str = "0.0.0.0", port: int = 8000, debug: bool = False):
    """Iniciar servidor de desarrollo."""
    print("🚀 Iniciando API Server para Conversor de Audio a Texto")
    print(f"📡 Servidor: http://{host}:{port}")
    print(f"📚 Documentación: http://{host}:{port}/docs")
    print("-" * 50)
    
    uvicorn.run(
        "api_server:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info" if debug else "warning"
    )

if __name__ == "__main__":
    start_server(debug=True)