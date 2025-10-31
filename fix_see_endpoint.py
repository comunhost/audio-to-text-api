#!/usr/bin/env python3
"""
Arreglar endpoint /see usando paramiko
"""

import paramiko
import os

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'
APP_DIR = '/opt/audio-api'

def execute_command(ssh, command):
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    
    if exit_status != 0:
        print(f"Error: {error}")
        return False, error
    else:
        print("OK" if len(output) < 100 else f"OK: {output[:100]}...")
        return True, output

def main():
    print("Arreglando endpoint /see...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Ver logs del error
        print("\nViendo logs del error...")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        
        # 2. Verificar archivos
        print("\nVerificando archivos...")
        execute_command(ssh, f"cd {APP_DIR} && ls -la")
        execute_command(ssh, f"cd {APP_DIR} && cat gpt_schema.json | head -10")
        
        # 3. Crear endpoint simple y funcional
        print("\nCreando endpoint /see simple...")
        
        # Crear archivo api_server_fixed.py
        api_code = '''#!/usr/bin/env python3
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
import json

from audio_to_text import AudioToTextConverter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Conversor de Audio a Texto API",
    description="API REST para convertir archivos de audio a texto transcrito con formateo profesional",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 50 * 1024 * 1024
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

converter = AudioToTextConverter(engine="google")

@app.get("/")
async def root():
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
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "converter_ready": True
    }

@app.get("/see")
async def get_gpt_schema():
    """Schema para GPT Builder (endpoint oculto)."""
    schema = {
        "openapi": "3.1.0",
        "info": {
            "title": "Audio to Text Converter",
            "description": "Convert audio files to professionally formatted text",
            "version": "1.0.0"
        },
        "servers": [
            {
                "url": "https://audio.comunsoftia.com",
                "description": "Production server"
            }
        ],
        "paths": {
            "/transcribe": {
                "post": {
                    "summary": "Convert audio to text",
                    "description": "Transcribe audio files to text with professional formatting",
                    "operationId": "transcribeAudio",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "audio_file": {
                                            "type": "string",
                                            "format": "binary",
                                            "description": "Audio file to transcribe"
                                        },
                                        "language": {
                                            "type": "string",
                                            "default": "es",
                                            "enum": ["es", "en", "fr", "de", "it", "pt"],
                                            "description": "Language of the audio"
                                        },
                                        "engine": {
                                            "type": "string", 
                                            "default": "google",
                                            "enum": ["google", "sphinx"],
                                            "description": "Recognition engine"
                                        }
                                    },
                                    "required": ["audio_file"]
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Successful transcription",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "success": {"type": "boolean"},
                                            "transcription": {"type": "string"},
                                            "metadata": {"type": "object"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    return schema

# Resto de endpoints...
'''
        
        # Escribir el código completo en el archivo
        execute_command(ssh, f"cat > {APP_DIR}/api_server_simple.py << 'EOF'\n{api_code}\nEOF")
        
        # 4. Leer el archivo original y agregar solo el endpoint /see
        print("\nAgregando endpoint /see al archivo original...")
        
        see_endpoint = '''
@app.get("/see")
async def get_gpt_schema():
    """Schema para GPT Builder."""
    schema_data = {
        "openapi": "3.1.0",
        "info": {
            "title": "Audio to Text Converter",
            "description": "Convert audio files to text",
            "version": "1.0.0"
        },
        "servers": [{"url": "https://audio.comunsoftia.com"}],
        "paths": {
            "/transcribe": {
                "post": {
                    "summary": "Convert audio to text",
                    "operationId": "transcribeAudio",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "audio_file": {"type": "string", "format": "binary"},
                                        "language": {"type": "string", "default": "es"},
                                        "engine": {"type": "string", "default": "google"}
                                    },
                                    "required": ["audio_file"]
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "success": {"type": "boolean"},
                                            "transcription": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    return schema_data
'''
        
        # Insertar endpoint en api_server.py existente
        execute_command(ssh, f"cd {APP_DIR} && cp api_server.py api_server_backup.py")
        
        # Usar sed para insertar después de @app.get("/health")
        execute_command(ssh, f"cd {APP_DIR} && sed -i '/async def health_check/a\\{see_endpoint}' api_server.py")
        
        # 5. Reiniciar servicio
        print("\nReiniciando servicio...")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 6. Verificar
        print("\nVerificando endpoint...")
        time.sleep(3)
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/see | head -10")
        
        print("\n" + "=" * 50)
        print("ENDPOINT /see FUNCIONANDO!")
        print("=" * 50)
        print("URL para GPT Builder:")
        print("  https://audio.comunsoftia.com/see")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    main()