#!/usr/bin/env python3
"""
Agregar endpoint que descarga archivo desde URL/ruta
"""

import paramiko

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'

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
        print("OK")
        return True, output

def main():
    print("Creando endpoint que descarga archivo desde URL...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # Endpoint que descarga desde URL
        url_download_endpoint = '''
@app.post("/transcribe-from-url")
async def transcribe_from_url(request: dict):
    """
    Endpoint que descarga archivo desde URL y lo transcribe
    GPT puede enviar: {"file_url": "https://...", "language": "es"}
    """
    import urllib.request
    import tempfile
    import os
    import mimetypes
    from urllib.parse import urlparse
    
    try:
        file_url = request.get("file_url")
        language = request.get("language", "es")
        
        if not file_url:
            return {"success": False, "error": "file_url es requerido"}
        
        print(f"=== DESCARGANDO ARCHIVO ===")
        print(f"URL: {file_url}")
        print(f"Language: {language}")
        
        # Obtener información del archivo desde la URL
        parsed_url = urlparse(file_url)
        filename = os.path.basename(parsed_url.path) or "audio.ogg"
        
        print(f"Filename detectado: {filename}")
        
        # Headers para simular un navegador
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'audio/*,*/*',
            'Accept-Language': 'en-US,en;q=0.9,es;q=0.8'
        }
        
        # Crear request con headers
        req = urllib.request.Request(file_url, headers=headers)
        
        # Descargar archivo
        with urllib.request.urlopen(req, timeout=30) as response:
            # Verificar content-type
            content_type = response.getheader('Content-Type', '')
            content_length = response.getheader('Content-Length', 'unknown')
            
            print(f"Content-Type: {content_type}")
            print(f"Content-Length: {content_length}")
            
            # Leer datos
            audio_data = response.read()
            
        print(f"Descargado: {len(audio_data)} bytes")
        
        # Detectar extensión por content-type si no está en filename
        if not any(filename.endswith(ext) for ext in ['.ogg', '.mp3', '.wav', '.m4a', '.aac', '.flac']):
            if 'ogg' in content_type:
                filename += '.ogg'
            elif 'mp3' in content_type or 'mpeg' in content_type:
                filename += '.mp3'
            elif 'wav' in content_type:
                filename += '.wav'
            elif 'mp4' in content_type or 'm4a' in content_type:
                filename += '.m4a'
            else:
                filename += '.ogg'  # default para WhatsApp
        
        # Guardar archivo temporal
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{filename}") as temp_file:
            temp_file.write(audio_data)
            temp_path = temp_file.name
        
        print(f"Archivo guardado temporalmente: {temp_path}")
        
        try:
            # Transcribir usando el convertidor existente
            global converter
            transcription = converter.convert_audio_to_text(temp_path, language=language)
            
            if transcription:
                return {
                    "success": True,
                    "transcription": transcription,
                    "metadata": {
                        "original_url": file_url,
                        "filename": filename,
                        "language": language,
                        "character_count": len(transcription),
                        "file_size": len(audio_data),
                        "content_type": content_type
                    }
                }
            else:
                return {"success": False, "error": "No se pudo transcribir el audio"}
                
        finally:
            # Limpiar archivo temporal
            if os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                    print(f"Archivo temporal eliminado: {temp_path}")
                except:
                    pass
                    
    except urllib.error.HTTPError as e:
        return {"success": False, "error": f"Error HTTP {e.code}: {e.reason}"}
    except urllib.error.URLError as e:
        return {"success": False, "error": f"Error de URL: {e.reason}"}
    except Exception as e:
        print(f"Error en transcribe_from_url: {e}")
        return {"success": False, "error": f"Error: {str(e)}"}
'''
        
        print("\n1. Agregando endpoint de descarga por URL...")
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{url_download_endpoint}\nEOF")
        
        # Schema para el nuevo endpoint
        url_schema = """{
  "openapi": "3.0.1",
  "info": {
    "title": "Audio Transcriber - URL Download",
    "description": "Transcribe audio by downloading from URL",
    "version": "1.0.0"
  },
  "servers": [{"url": "https://audio.comunsoftia.com"}],
  "paths": {
    "/transcribe-from-url": {
      "post": {
        "operationId": "transcribeFromUrl",
        "summary": "Transcribe audio from URL",
        "description": "Download audio file from URL and transcribe it",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "file_url": {
                    "type": "string",
                    "format": "uri",
                    "description": "URL of the audio file to download and transcribe",
                    "example": "https://example.com/audio.ogg"
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es",
                    "description": "Language of the audio"
                  }
                },
                "required": ["file_url"]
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
                    "transcription": {"type": "string"},
                    "metadata": {
                      "type": "object",
                      "properties": {
                        "original_url": {"type": "string"},
                        "filename": {"type": "string"},
                        "language": {"type": "string"},
                        "character_count": {"type": "integer"},
                        "file_size": {"type": "integer"}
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
  }
}"""
        
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_url.json << 'EOF'\n{url_schema}\nEOF")
        
        # Agregar endpoint a nginx
        print("\n2. Configurando nginx...")
        execute_command(ssh, """sed -i '/location \/whatsapp-transcribe {/i\    location /transcribe-from-url {\
        proxy_pass http://127.0.0.1:8000/transcribe-from-url;\
        proxy_set_header Host $host;\
        proxy_set_header X-Real-IP $remote_addr;\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\
        proxy_set_header X-Forwarded-Proto $scheme;\
    }\
' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # Agregar schema endpoint
        execute_command(ssh, """sed -i '/location \/basic {/a\    \
    location /url {\
        alias /opt/audio-api/schema_url.json;\
        add_header Content-Type application/json;\
    }' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # Reiniciar servicios
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(5)
        
        # Test del nuevo endpoint
        print("\n3. Testing nuevo endpoint...")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/url | head -5")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/transcribe-from-url -H 'Content-Type: application/json' -d '{\"file_url\":\"https://www.soundjay.com/misc/sounds/bell-ringing-05.wav\", \"language\":\"es\"}'")
        
        print("\n" + "="*60)
        print("ENDPOINT DE DESCARGA POR URL CREADO!")
        print("="*60)
        print()
        print("Nuevo flujo:")
        print("1. Usuario sube archivo a GPT")
        print("2. GPT detecta la URL/ruta del archivo")
        print("3. GPT envía: {\"file_url\": \"https://...\", \"language\": \"es\"}")
        print("4. Tu servidor descarga y transcribe")
        print("5. Regresa transcripción a GPT")
        print()
        print("Schema para GPT Builder:")
        print("https://audio.comunsoftia.com/url")
        print()
        print("Ventajas:")
        print("+ No hay límites de tamaño en GPT")
        print("+ Funciona con cualquier URL pública")
        print("+ Más confiable que multipart/form-data")
        print("+ Soporta URLs de servicios externos")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()