#!/usr/bin/env python3
"""
Debug request vacío de GPT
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
    print("Diagnosticando requests vacíos de GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Ver logs recientes
        print("\n1. Logs recientes de nginx:")
        execute_command(ssh, "tail -n 20 /var/log/nginx/access.log")
        
        print("\n2. Logs recientes de la API:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        
        # 3. El problema: GPT necesita un schema diferente
        print("\n3. Creando schema compatible con funciones de GPT...")
        
        # Schema que funciona con GPT Functions
        gpt_function_schema = """{
  "openapi": "3.1.0",
  "info": {
    "title": "Audio to Text Converter",
    "description": "Convert audio files to text with professional formatting",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://audio.comunsoftia.com"
    }
  ],
  "paths": {
    "/transcribe-simple": {
      "post": {
        "summary": "Transcribe audio to text",
        "description": "Convert audio files to professionally formatted text",
        "operationId": "transcribeAudio",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "audio_base64": {
                    "type": "string",
                    "description": "Audio file encoded in base64"
                  },
                  "filename": {
                    "type": "string", 
                    "description": "Original filename",
                    "default": "audio.ogg"
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es",
                    "description": "Audio language"
                  }
                },
                "required": ["audio_base64"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Transcription successful",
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
                        "language": {"type": "string"},
                        "character_count": {"type": "integer"}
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

        # 4. Crear endpoint simple que funcione con JSON
        print("\n4. Creando endpoint /transcribe-simple...")
        
        simple_endpoint = '''
@app.post("/transcribe-simple")
async def transcribe_simple(request: dict):
    """
    Endpoint simple para GPT que acepta JSON directo.
    """
    try:
        # Extraer datos del JSON
        audio_base64 = request.get("audio_base64")
        filename = request.get("filename", "audio.ogg")
        language = request.get("language", "es")
        
        if not audio_base64:
            raise HTTPException(status_code=400, detail="audio_base64 is required")
        
        # Decodificar y procesar
        import base64
        import tempfile
        import os
        
        audio_bytes = base64.b64decode(audio_base64)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{filename}") as temp_file:
            temp_file.write(audio_bytes)
            temp_file_path = temp_file.name
        
        try:
            global converter
            transcription = converter.convert_audio_to_text(temp_file_path, language=language)
            
            if transcription:
                return {
                    "success": True,
                    "transcription": transcription,
                    "metadata": {
                        "filename": filename,
                        "language": language,
                        "character_count": len(transcription)
                    }
                }
            else:
                return {"success": False, "error": "Transcription failed"}
                
        finally:
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        return {"success": False, "error": str(e)}
'''
        
        # Agregar endpoint
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{simple_endpoint}\nEOF")
        
        # Guardar schema
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_simple.json << 'EOF'\n{gpt_function_schema}\nEOF")
        
        # 5. Agregar endpoint a nginx
        execute_command(ssh, """sed -i '/location \/gpt {/a\\    location /simple {\
        alias /opt/audio-api/schema_simple.json;\
        add_header Content-Type application/json;\
        add_header Access-Control-Allow-Origin "*";\
    }' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 6. Reiniciar servicios
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 7. Test
        import time
        time.sleep(5)
        
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/simple | head -10")
        
        print("\n" + "=" * 60)
        print("NUEVO SCHEMA SIMPLE CREADO!")
        print("=" * 60)
        print("")
        print("Opciones para GPT Builder:")
        print("  Opcion 1: https://audio.comunsoftia.com/simple")
        print("  Opcion 2: https://audio.comunsoftia.com/gpt")  
        print("  Opcion 3: https://audio.comunsoftia.com/see")
        print("")
        print("Prueba con el schema 'simple' primero!")
        print("Este acepta JSON directo que GPT puede manejar mejor.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()