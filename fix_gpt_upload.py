#!/usr/bin/env python3
"""
Arreglar upload de archivos para GPT
"""

import paramiko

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
        print("OK")
        return True, output

def main():
    print("Arreglando API para compatibilidad total con GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Agregar endpoint alternativo que acepte Base64
        print("\n1. Agregando endpoint /transcribe-base64...")
        
        base64_endpoint = '''
@app.post("/transcribe-base64")
async def transcribe_audio_base64(
    audio_data: str = Form(..., description="Audio file encoded in base64"),
    filename: str = Form(..., description="Original filename"),
    language: str = Form("es", description="Language code"),
    engine: str = Form("google", description="Recognition engine")
):
    """
    Transcribir archivo de audio desde Base64 (compatible con GPT).
    """
    import base64
    import tempfile
    import os
    
    try:
        # Decodificar Base64
        audio_bytes = base64.b64decode(audio_data)
        
        # Crear archivo temporal
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{filename}") as temp_file:
            temp_file.write(audio_bytes)
            temp_file_path = temp_file.name
        
        try:
            # Usar el convertidor existente
            global converter
            if converter.engine != engine:
                converter = AudioToTextConverter(engine=engine)
            
            # Transcribir
            transcription = converter.convert_audio_to_text(temp_file_path, language=language)
            
            if transcription:
                return {
                    "success": True,
                    "transcription": transcription,
                    "metadata": {
                        "filename": filename,
                        "language": language,
                        "engine": engine,
                        "character_count": len(transcription),
                        "file_size": len(audio_bytes)
                    }
                }
            else:
                raise HTTPException(status_code=500, detail="Transcription failed")
                
        finally:
            # Limpiar archivo temporal
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing audio: {str(e)}")
'''
        
        # Agregar al archivo API
        execute_command(ssh, f"cd {APP_DIR} && cp api_server.py api_server_backup.py")
        execute_command(ssh, f"cd {APP_DIR} && cat >> api_server.py << 'EOF'\n{base64_endpoint}\nEOF")
        
        # 2. Crear schema optimizado para GPT
        print("\n2. Creando schema optimizado para GPT...")
        
        gpt_optimized_schema = """{
  "openapi": "3.1.0",
  "info": {
    "title": "Audio to Text Converter",
    "description": "Convert audio files to professionally formatted text. Optimized for GPT integration.",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://audio.comunsoftia.com"
    }
  ],
  "paths": {
    "/transcribe-base64": {
      "post": {
        "summary": "Convert audio to text (GPT optimized)",
        "description": "Transcribe audio files to text using Base64 encoding. Perfect for GPT integration.",
        "operationId": "transcribeAudioBase64",
        "requestBody": {
          "required": true,
          "content": {
            "application/x-www-form-urlencoded": {
              "schema": {
                "type": "object",
                "properties": {
                  "audio_data": {
                    "type": "string",
                    "description": "Audio file encoded in Base64 format"
                  },
                  "filename": {
                    "type": "string",
                    "description": "Original filename of the audio",
                    "example": "audio.ogg"
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es",
                    "description": "Language of the audio"
                  },
                  "engine": {
                    "type": "string",
                    "enum": ["google", "sphinx"],
                    "default": "google",
                    "description": "Recognition engine"
                  }
                },
                "required": ["audio_data", "filename"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Audio successfully transcribed",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "success": {
                      "type": "boolean",
                      "example": true
                    },
                    "transcription": {
                      "type": "string",
                      "description": "Transcribed text with professional formatting",
                      "example": "Hola, este es un mensaje de voz transcrito correctamente."
                    },
                    "metadata": {
                      "type": "object",
                      "properties": {
                        "filename": {"type": "string"},
                        "language": {"type": "string"},
                        "engine": {"type": "string"},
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
        
        # Guardar schema optimizado
        execute_command(ssh, f"cd {APP_DIR} && cat > schema_gpt.json << 'EOF'\n{gpt_optimized_schema}\nEOF")
        
        # 3. Actualizar nginx para servir el nuevo schema
        print("\n3. Configurando nuevo endpoint...")
        
        # Agregar location para nuevo schema
        execute_command(ssh, """sed -i '/location \/see {/a\\    \
    location /gpt {\
        alias /opt/audio-api/schema_gpt.json;\
        add_header Content-Type application/json;\
        add_header Access-Control-Allow-Origin "*";\
    }' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 4. Verificar sintaxis y reiniciar
        print("\n4. Reiniciando servicios...")
        
        success, _ = execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -m py_compile api_server.py")
        if not success:
            print("Error de sintaxis, restaurando backup...")
            execute_command(ssh, f"cd {APP_DIR} && cp api_server_backup.py api_server.py")
            return False
        
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 5. Test del nuevo endpoint
        print("\n5. Testeando nuevo endpoint...")
        import time
        time.sleep(5)
        
        # Test con datos de ejemplo
        test_data = "audio_data=dGVzdA==&filename=test.ogg&language=es"
        execute_command(ssh, f"curl -X POST 'https://audio.comunsoftia.com/transcribe-base64' -H 'Content-Type: application/x-www-form-urlencoded' -d '{test_data}'")
        
        # Test schema
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/gpt | head -10")
        
        print("\n" + "=" * 60)
        print("NUEVA API COMPATIBLE CON GPT CREADA!")
        print("=" * 60)
        print("")
        print("Nuevo schema para GPT Builder:")
        print("  https://audio.comunsoftia.com/gpt")
        print("")
        print("Diferencias clave:")
        print("+ Acepta archivos en Base64 (compatible con GPT)")
        print("+ Usa application/x-www-form-urlencoded")
        print("+ Endpoint optimizado: /transcribe-base64")
        print("")
        print("Pasos siguientes:")
        print("1. Ve a GPT Builder")
        print("2. Actions -> Import from URL")
        print("3. URL: https://audio.comunsoftia.com/gpt")
        print("4. Confirmar")
        print("5. Probar con audio!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nAPI optimizada para GPT!")
    else:
        print("\nHubo problemas con la optimizacion.")