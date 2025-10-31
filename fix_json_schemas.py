#!/usr/bin/env python3
"""
Arreglar schemas JSON malformados
"""

import paramiko
import time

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
    print("Arreglando schemas JSON malformados...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        # Reintentar conexión
        for attempt in range(3):
            try:
                ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
                break
            except:
                print(f"Intento {attempt + 1} fallido, reintentando...")
                time.sleep(5)
        
        # Schema minimal CORRECTO
        minimal_schema = """{
  "openapi": "3.0.1",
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
        
        # Schema ultra básico
        basic_schema = """{
  "openapi": "3.0.1",
  "info": {
    "title": "Audio Transcriber",
    "version": "1.0.0"
  },
  "servers": [{"url": "https://audio.comunsoftia.com"}],
  "paths": {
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
                    "format": "binary"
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
}"""
        
        # Recrear schemas correctos
        print("\n1. Recreando schema minimal...")
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_minimal.json << 'EOF'\n{minimal_schema}\nEOF")
        
        print("\n2. Creando schema básico...")
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_basic.json << 'EOF'\n{basic_schema}\nEOF")
        
        # Agregar /basic a nginx si no existe
        print("\n3. Configurando endpoint /basic...")
        success, config = execute_command(ssh, "cat /etc/nginx/sites-available/audio.comunsoftia.com")
        
        if "/basic" not in config:
            new_config = config.replace(
                '    location /minimal {\n        alias /opt/audio-api/schema_minimal.json;\n        add_header Content-Type application/json;\n    }',
                '''    location /minimal {
        alias /opt/audio-api/schema_minimal.json;
        add_header Content-Type application/json;
    }
    
    location /basic {
        alias /opt/audio-api/schema_basic.json;
        add_header Content-Type application/json;
    }'''
            )
            execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{new_config}\nEOF")
        
        # Reload nginx
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        
        # Test schemas
        print("\n4. Verificando schemas:")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/basic | head -5")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/minimal | head -5")
        
        print("\n" + "="*60)
        print("SCHEMAS JSON ARREGLADOS!")
        print("="*60)
        print()
        print("Prueba estos schemas CORREGIDOS en GPT Builder:")
        print("1. https://audio.comunsoftia.com/basic    ← ¡MÁS SIMPLE!")
        print("2. https://audio.comunsoftia.com/minimal")
        print()
        print("También puedes:")
        print("1. Copiar el JSON directamente y pegarlo en GPT Builder")
        print("2. Crear action manualmente en lugar de importar")
        print()
        print("El schema usa OpenAPI 3.0.1 que es más compatible")
        print("con GPT Builder que 3.1.0")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()