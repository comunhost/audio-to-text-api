#!/usr/bin/env python3
"""
Arreglar compatibilidad con OpenAI GPT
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
    print("Arreglando compatibilidad con OpenAI GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Configurar nginx para OpenAI GPT
        print("\n1. Configurando nginx para OpenAI...")
        
        nginx_config = """server {
    listen 80;
    server_name audio.comunsoftia.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name audio.comunsoftia.com;

    ssl_certificate /etc/letsencrypt/live/audio.comunsoftia.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/audio.comunsoftia.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 100M;
    proxy_read_timeout 300s;
    proxy_connect_timeout 75s;
    proxy_send_timeout 300s;
    
    # Headers para compatibilidad con OpenAI
    add_header Access-Control-Allow-Origin "*" always;
    add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;
    add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
    add_header Access-Control-Expose-Headers "Content-Length,Content-Range" always;
    
    # Endpoint especial para GPT Builder
    location /see {
        alias /opt/audio-api/schema.json;
        add_header Content-Type application/json;
    }
    
    # Manejar OPTIONS requests (CORS preflight)
    location /transcribe {
        if ($request_method = 'OPTIONS') {
            add_header Access-Control-Allow-Origin "*" always;
            add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
            add_header Access-Control-Max-Age 1728000;
            add_header Content-Type text/plain;
            add_header Content-Length 0;
            return 204;
        }
        
        proxy_pass http://127.0.0.1:8000/transcribe;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port $server_port;
    }
    
    # API principal
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port $server_port;
    }
}"""
        
        # Escribir configuración
        execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{nginx_config}\nEOF")
        
        # 2. Actualizar el schema para ser más específico
        print("\n2. Actualizando schema para OpenAI...")
        
        gpt_schema = """{
  "openapi": "3.1.0",
  "info": {
    "title": "Audio to Text Converter",
    "description": "Convert audio files to professionally formatted text using advanced speech recognition. Supports WhatsApp OGG files, MP3, WAV, and more.",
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
        "summary": "Convert audio file to text",
        "description": "Transcribe audio files to text with professional formatting. Automatically detects language and applies proper punctuation.",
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
                    "description": "Audio file to transcribe. Supported formats: OGG (WhatsApp), MP3, WAV, M4A, AAC, FLAC. Maximum size: 50MB."
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt", "ca"],
                    "default": "es",
                    "description": "Language of the audio content for better transcription accuracy"
                  },
                  "engine": {
                    "type": "string",
                    "enum": ["google", "sphinx"],
                    "default": "google",
                    "description": "Speech recognition engine to use"
                  },
                  "format_output": {
                    "type": "boolean",
                    "default": true,
                    "description": "Apply professional formatting (punctuation, capitalization)"
                  }
                },
                "required": ["audio_file"]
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
                      "example": true,
                      "description": "Indicates if transcription was successful"
                    },
                    "transcription": {
                      "type": "string",
                      "description": "The transcribed text with professional formatting",
                      "example": "Hola, este es un mensaje de voz de WhatsApp que ha sido transcrito correctamente con puntuación y formato profesional."
                    },
                    "metadata": {
                      "type": "object",
                      "description": "Additional information about the transcription",
                      "properties": {
                        "duration": {
                          "type": "number",
                          "description": "Audio duration in seconds"
                        },
                        "file_size": {
                          "type": "integer",
                          "description": "File size in bytes"
                        },
                        "language": {
                          "type": "string",
                          "description": "Language used for transcription"
                        },
                        "engine": {
                          "type": "string",
                          "description": "Recognition engine used"
                        },
                        "character_count": {
                          "type": "integer",
                          "description": "Number of characters in transcription"
                        },
                        "processing_time": {
                          "type": "number",
                          "description": "Processing time in seconds"
                        }
                      }
                    }
                  },
                  "required": ["success", "transcription"]
                }
              }
            }
          },
          "400": {
            "description": "Invalid request or unsupported file format",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "success": {
                      "type": "boolean",
                      "example": false
                    },
                    "error": {
                      "type": "string",
                      "description": "Error description"
                    },
                    "error_code": {
                      "type": "string",
                      "enum": ["INVALID_FILE", "UNSUPPORTED_FORMAT", "FILE_TOO_LARGE", "INVALID_LANGUAGE"]
                    }
                  }
                }
              }
            }
          },
          "500": {
            "description": "Internal server error during transcription",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "success": {
                      "type": "boolean",
                      "example": false
                    },
                    "error": {
                      "type": "string",
                      "description": "Internal error description"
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
        
        # Guardar schema actualizado
        execute_command(ssh, f"cat > /opt/audio-api/schema.json << 'EOF'\n{gpt_schema}\nEOF")
        
        # 3. Verificar y aplicar configuración
        print("\n3. Aplicando configuración...")
        success, _ = execute_command(ssh, "nginx -t")
        if success:
            execute_command(ssh, "systemctl reload nginx")
        else:
            print("Error en configuración nginx")
            return False
        
        # 4. Agregar logging mejorado a la API
        print("\n4. Configurando logging detallado...")
        
        # Crear script de monitoreo
        monitor_script = """#!/bin/bash
echo "Monitoreando requests de OpenAI GPT..."
tail -f /var/log/nginx/access.log | grep -E "(transcribe|see|chat\.openai\.com)" --line-buffered
"""
        
        execute_command(ssh, f"cat > /opt/audio-api/monitor.sh << 'EOF'\n{monitor_script}\nEOF")
        execute_command(ssh, "chmod +x /opt/audio-api/monitor.sh")
        
        # 5. Test final
        print("\n5. Testeando configuración...")
        
        # Test CORS
        execute_command(ssh, "curl -H 'Origin: https://chat.openai.com' -H 'Access-Control-Request-Method: POST' -X OPTIONS https://audio.comunsoftia.com/transcribe -I")
        
        # Test endpoint
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe")
        
        # Test schema
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/see | python3 -c 'import json, sys; json.load(sys.stdin); print(\"Schema JSON valido\")'")
        
        print("\n" + "=" * 60)
        print("CONFIGURACION ACTUALIZADA PARA OPENAI GPT!")
        print("=" * 60)
        print("")
        print("Cambios aplicados:")
        print("✓ Headers CORS completos para OpenAI")
        print("✓ Manejo de OPTIONS requests (preflight)")
        print("✓ Timeouts aumentados para archivos grandes")
        print("✓ Schema mejorado con ejemplos detallados")
        print("✓ Logging mejorado para debugging")
        print("")
        print("URLs para GPT Builder:")
        print("  Schema: https://audio.comunsoftia.com/see")
        print("  API: https://audio.comunsoftia.com/transcribe")
        print("")
        print("Para monitorear requests:")
        print("  /opt/audio-api/monitor.sh")
        print("")
        print("Intenta configurar el GPT nuevamente!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nCompatibilidad con OpenAI GPT mejorada!")
    else:
        print("\nHubo problemas con la configuracion.")