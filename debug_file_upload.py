#!/usr/bin/env python3
"""
Debug que pasa cuando GPT intenta subir archivos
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
    print("Agregando logs detallados para debug...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Crear endpoint con logs súper detallados
        print("\n1. Creando endpoint con logs detallados...")
        
        debug_endpoint = '''
@app.post("/debug-upload")
async def debug_upload(request: Request):
    """
    Endpoint para debuggear que pasa con los uploads
    """
    import json
    
    try:
        # Log completo del request
        headers = dict(request.headers)
        method = request.method
        url = str(request.url)
        
        print(f"=== DEBUG UPLOAD ===")
        print(f"Method: {method}")
        print(f"URL: {url}")
        print(f"Headers: {json.dumps(headers, indent=2)}")
        
        # Obtener body raw
        body = await request.body()
        content_type = headers.get("content-type", "")
        
        print(f"Content-Type: {content_type}")
        print(f"Body size: {len(body)} bytes")
        print(f"Body preview: {body[:200]}")
        
        response_data = {
            "received": True,
            "method": method,
            "url": url,
            "headers": headers,
            "content_type": content_type,
            "body_size": len(body),
            "body_preview": body[:200].decode('utf-8', errors='ignore') if body else None
        }
        
        # Si es multipart, intentar parsearlo
        if "multipart/form-data" in content_type:
            try:
                form = await request.form()
                form_data = {}
                
                for key, value in form.items():
                    if hasattr(value, 'filename'):  # Es un archivo
                        file_content = await value.read()
                        form_data[key] = {
                            "type": "file",
                            "filename": value.filename,
                            "content_type": value.content_type,
                            "size": len(file_content)
                        }
                        print(f"Archivo recibido: {value.filename}, size: {len(file_content)}, type: {value.content_type}")
                    else:  # Es un campo normal
                        form_data[key] = {
                            "type": "field",
                            "value": str(value)
                        }
                
                response_data["form_data"] = form_data
                
            except Exception as e:
                response_data["multipart_error"] = str(e)
                print(f"Error parsing multipart: {e}")
        
        # Si es JSON
        elif "application/json" in content_type:
            try:
                json_data = json.loads(body)
                response_data["json_data"] = json_data
                print(f"JSON data: {json.dumps(json_data, indent=2)}")
            except Exception as e:
                response_data["json_error"] = str(e)
                print(f"Error parsing JSON: {e}")
        
        print(f"=== END DEBUG ===")
        
        return response_data
        
    except Exception as e:
        print(f"Debug endpoint error: {e}")
        return {"error": str(e)}
'''
        
        # Agregar endpoint debug
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{debug_endpoint}\nEOF")
        
        # 2. Agregar a nginx
        execute_command(ssh, "sed -i '/location \\/transcribe {/i\\    location /debug-upload {\\\n        proxy_pass http://127.0.0.1:8000/debug-upload;\\\n        proxy_set_header Host $host;\\\n        proxy_set_header X-Real-IP $remote_addr;\\\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\\\n        proxy_set_header X-Forwarded-Proto $scheme;\\\n    }\\\n' /etc/nginx/sites-available/audio.comunsoftia.com")
        
        # 3. Actualizar schema para incluir más formatos
        print("\n2. Actualizando schema para más formatos...")
        
        extended_schema = """{
  "openapi": "3.0.1",
  "info": {
    "title": "Audio Transcriber",
    "version": "1.0.0"
  },
  "servers": [{"url": "https://audio.comunsoftia.com"}],
  "paths": {
    "/debug-upload": {
      "post": {
        "operationId": "debugUpload",
        "summary": "Debug file upload",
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
                    "description": "Audio file (ogg, mp3, wav, m4a, aac, flac)"
                  },
                  "any_file": {
                    "type": "string", 
                    "format": "binary",
                    "description": "Any file for testing"
                  }
                }
              }
            },
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "test": {"type": "string"}
                }
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Debug info",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object"
                }
              }
            }
          }
        }
      }
    },
    "/gpt-transcribe": {
      "post": {
        "operationId": "transcribeAudio",
        "summary": "Transcribe audio file",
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
                    "description": "Audio file (.ogg, .mp3, .wav, .m4a, .aac, .flac)"
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es"
                  }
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
        
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_debug.json << 'EOF'\n{extended_schema}\nEOF")
        
        # Agregar /debug endpoint a nginx
        execute_command(ssh, "sed -i '/location \\/basic {/a\\    \\\n    location /debug {\\\n        alias /opt/audio-api/schema_debug.json;\\\n        add_header Content-Type application/json;\\\n    }' /etc/nginx/sites-available/audio.comunsoftia.com")
        
        # 4. Reiniciar servicios
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(5)
        
        # 5. Test
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/debug | head -5")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/debug-upload -H 'Content-Type: application/json' -d '{\"test\":\"hello\"}'")
        
        print("\n" + "="*60)
        print("ENDPOINT DEBUG CREADO!")
        print("="*60)
        print()
        print("Ahora prueba estos schemas en GPT Builder:")
        print("1. https://audio.comunsoftia.com/debug   <- Para debuggear")
        print("2. https://audio.comunsoftia.com/basic")
        print()
        print("El endpoint /debug-upload te mostrará exactamente:")
        print("- Qué headers envía GPT")
        print("- Qué tipo de contenido envía")
        print("- Si el archivo llega o no")
        print("- Detalles del archivo (nombre, tamaño, tipo)")
        print()
        print("También verifica en los logs del servidor:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 10")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()