#!/usr/bin/env python3
"""
Debug del endpoint /see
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
    
    print(f"Exit code: {exit_status}")
    if output:
        print(f"Output: {output}")
    if error:
        print(f"Error: {error}")
    
    return exit_status == 0, output

def main():
    print("Debuggeando endpoint /see...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Verificar archivo schema.json
        print("\n1. Verificando archivo schema.json...")
        execute_command(ssh, "cat /opt/audio-api/schema.json")
        
        # 2. Verificar configuracion nginx
        print("\n2. Verificando nginx...")
        execute_command(ssh, "nginx -t")
        execute_command(ssh, "cat /etc/nginx/sites-available/audio.comunsoftia.com | grep -A 5 -B 5 see")
        
        # 3. Test directo del endpoint
        print("\n3. Test directo del endpoint...")
        execute_command(ssh, "curl -v https://audio.comunsoftia.com/see")
        
        # 4. Verificar headers
        print("\n4. Verificando headers...")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/see")
        
        # 5. Crear version correcta del schema
        print("\n5. Creando schema compatible con GPT...")
        
        # Schema optimizado para GPT Builder
        gpt_schema = """{
  "openapi": "3.1.0",
  "info": {
    "title": "Audio to Text Converter",
    "description": "Convert audio files to professionally formatted text using advanced speech recognition",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://audio.comunsoftia.com"
    }
  ],
  "paths": {
    "/transcribe": {
      "post": {
        "summary": "Convert audio file to text",
        "description": "Transcribe audio files to text with professional formatting",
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
                    "description": "Audio file to transcribe (OGG, MP3, WAV, M4A, etc.)"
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
                    "description": "Speech recognition engine"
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
                        "duration": {"type": "number"},
                        "language": {"type": "string"},
                        "character_count": {"type": "integer"}
                      }
                    }
                  },
                  "required": ["success", "transcription"]
                }
              }
            }
          },
          "400": {
            "description": "Bad request",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "success": {"type": "boolean", "example": false},
                    "error": {"type": "string"}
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
        
        # Guardar schema mejorado
        execute_command(ssh, f"cat > /opt/audio-api/schema.json << 'EOF'\n{gpt_schema}\nEOF")
        
        # 6. Verificar que el archivo es JSON valido
        print("\n6. Verificando JSON valido...")
        execute_command(ssh, "cd /opt/audio-api && python3 -m json.tool schema.json > /dev/null && echo 'JSON valido'")
        
        # 7. Test final
        print("\n7. Test final del endpoint...")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/see | head -10")
        
        # 8. Verificar acceso desde fuera
        print("\n8. Verificar acceso publico...")
        execute_command(ssh, "curl -s -o /dev/null -w '%{http_code}' https://audio.comunsoftia.com/see")
        
        print("\n" + "=" * 50)
        print("URLs para probar en GPT Builder:")
        print("=" * 50)
        print("Opcion 1: https://audio.comunsoftia.com/see")
        print("Opcion 2: https://audio.comunsoftia.com/openapi.json")
        print("")
        print("Si sigue sin funcionar, usa el archivo gpt_schema.json local")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()