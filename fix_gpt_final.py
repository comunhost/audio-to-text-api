#!/usr/bin/env python3
"""
Solucion final para GPT - endpoint ultra simple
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
    print("Creando endpoint ultra-simple para GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Endpoint simple que acepta URL de archivo
        print("\n1. Creando endpoint /gpt-transcribe...")
        
        gpt_endpoint = '''
@app.post("/gpt-transcribe")
async def gpt_transcribe(request: Request):
    """
    Endpoint ultra-simple para GPT que acepta archivos de audio
    """
    try:
        # Obtener el contenido raw del request
        body = await request.body()
        content_type = request.headers.get("content-type", "")
        
        print(f"Request body size: {len(body)}")
        print(f"Content-Type: {content_type}")
        
        # Si es JSON, intentar procesarlo
        if "application/json" in content_type:
            import json
            data = json.loads(body)
            print(f"JSON data: {data}")
            
            # Si contiene una URL de archivo
            if "file_url" in data:
                import urllib.request
                import tempfile
                import os
                
                file_url = data["file_url"]
                language = data.get("language", "es")
                
                # Descargar archivo
                with urllib.request.urlopen(file_url) as response:
                    audio_data = response.read()
                
                # Guardar temporalmente
                with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as temp_file:
                    temp_file.write(audio_data)
                    temp_path = temp_file.name
                
                try:
                    global converter
                    transcription = converter.convert_audio_to_text(temp_path, language=language)
                    
                    if transcription:
                        return {
                            "transcription": transcription,
                            "success": True
                        }
                    else:
                        return {"error": "Transcription failed", "success": False}
                        
                finally:
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
            
            # Si contiene audio en base64
            elif "audio_base64" in data:
                import base64
                import tempfile
                import os
                
                audio_bytes = base64.b64decode(data["audio_base64"])
                language = data.get("language", "es")
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as temp_file:
                    temp_file.write(audio_bytes)
                    temp_path = temp_file.name
                
                try:
                    global converter
                    transcription = converter.convert_audio_to_text(temp_path, language=language)
                    
                    if transcription:
                        return {
                            "transcription": transcription,
                            "success": True
                        }
                    else:
                        return {"error": "Transcription failed", "success": False}
                        
                finally:
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
        
        # Si es multipart (archivo directo)
        elif "multipart/form-data" in content_type:
            form = await request.form()
            
            if "audio_file" in form:
                audio_file = form["audio_file"]
                language = form.get("language", "es")
                
                # Procesar archivo
                import tempfile
                import os
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{audio_file.filename}") as temp_file:
                    content = await audio_file.read()
                    temp_file.write(content)
                    temp_path = temp_file.name
                
                try:
                    global converter
                    transcription = converter.convert_audio_to_text(temp_path, language=language)
                    
                    if transcription:
                        return {
                            "transcription": transcription,
                            "success": True
                        }
                    else:
                        return {"error": "Transcription failed", "success": False}
                        
                finally:
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
        
        # Request vacio o no reconocido
        return {
            "error": "No se encontro archivo de audio. Sube un archivo o proporciona audio_base64 o file_url",
            "success": False,
            "received_content_type": content_type,
            "body_size": len(body)
        }
        
    except Exception as e:
        return {
            "error": f"Error procesando request: {str(e)}",
            "success": False
        }
'''
        
        # Agregar endpoint
        execute_command(ssh, f"cd /opt/audio-api && cp api_server.py api_server_backup.py")
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'{gpt_endpoint}EOF")
        
        # 2. Schema minimalista
        print("\n2. Creando schema minimalista...")
        
        minimal_schema = """{
  "openapi": "3.1.0",
  "info": {
    "title": "Audio Transcriber",
    "description": "Convert audio to text",
    "version": "1.0.0"
  },
  "servers": [
    {"url": "https://audio.comunsoftia.com"}
  ],
  "paths": {
    "/gpt-transcribe": {
      "post": {
        "summary": "Transcribe audio",
        "description": "Upload audio file and get text transcription",
        "operationId": "transcribeAudio",
        "requestBody": {
          "required": true,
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
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es"
                  }
                },
                "required": ["audio_file"]
              }
            },
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "audio_base64": {
                    "type": "string",
                    "description": "Audio file in base64"
                  },
                  "file_url": {
                    "type": "string",
                    "description": "URL to audio file"
                  },
                  "language": {
                    "type": "string",
                    "default": "es"
                  }
                }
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
                    "transcription": {"type": "string"},
                    "success": {"type": "boolean"}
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
        
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_minimal.json << 'EOF'{minimal_schema}EOF")
        
        # 3. Agregar a nginx
        print("\n3. Configurando nginx...")
        
        execute_command(ssh, """sed -i '/location \/gpt {/a\\    location /minimal {\
        alias /opt/audio-api/schema_minimal.json;\
        add_header Content-Type application/json;\
        add_header Access-Control-Allow-Origin "*";\
    }' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 4. Reiniciar
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 5. Test
        import time
        time.sleep(5)
        
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/minimal | head -5")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/gpt-transcribe -H 'Content-Type: application/json' -d '{}'")
        
        print("\n" + "="*60)
        print("ENDPOINT ULTRA-SIMPLE CREADO!")
        print("="*60)
        print()
        print("Prueba estos schemas en GPT Builder:")
        print("1. https://audio.comunsoftia.com/minimal  (Más simple)")
        print("2. https://audio.comunsoftia.com/gpt      (Original)")
        print("3. https://audio.comunsoftia.com/see     (Fallback)")
        print()
        print("El nuevo endpoint /gpt-transcribe acepta:")
        print("✓ Archivos multipart (upload directo)")
        print("✓ JSON con audio_base64")
        print("✓ JSON con file_url")
        print("✓ Requests vacíos (para debugging)")
        print()
        print("¡Ahora GPT debería poder procesar tus audios!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nEndpoint ultra-simple listo para GPT!")
    else:
        print("\nHubo problemas.")