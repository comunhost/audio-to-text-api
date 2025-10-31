#!/usr/bin/env python3
"""
Debug schema import para GPT Builder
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
    print("Diagnosticando schema import...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Ver qué devuelve cada endpoint
        print("\n1. Verificando endpoints:")
        
        print("\n/minimal:")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/minimal")
        
        print("\n/gpt:")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/gpt")
        
        print("\n/see:")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        
        # 2. Crear schema ultra-básico que GPT Builder definitivamente acepta
        print("\n2. Creando schema ultra-básico...")
        
        ultra_basic_schema = """{
  "openapi": "3.0.1",
  "info": {
    "title": "Audio Transcriber",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://audio.comunsoftia.com"
    }
  ],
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
                    "transcription": {
                      "type": "string"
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
        
        # 3. Crear schema usando OpenAPI 3.0.1 (no 3.1.0)
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_basic.json << 'EOF'\n{ultra_basic_schema}\nEOF")
        
        # 4. Agregar endpoint /basic a nginx
        execute_command(ssh, """sed -i '/location \/minimal {/a\\    \
    location /basic {\
        alias /opt/audio-api/schema_basic.json;\
        add_header Content-Type application/json;\
        add_header Access-Control-Allow-Origin "*";\
    }' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 5. Reload nginx
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        
        # 6. Test nuevo endpoint
        print("\n3. Testing /basic endpoint:")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/basic")
        
        # 7. Verificar headers
        print("\n4. Verificando headers HTTP:")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/basic")
        
        print("\n" + "="*60)
        print("SCHEMA ULTRA-BÁSICO CREADO!")
        print("="*60)
        print()
        print("Prueba estos en orden de simplicidad:")
        print("1. https://audio.comunsoftia.com/basic   ← ¡MÁS SIMPLE!")
        print("2. https://audio.comunsoftia.com/minimal")
        print("3. https://audio.comunsoftia.com/gpt")
        print()
        print("Si /basic no funciona, el problema puede ser:")
        print("- GPT Builder no puede alcanzar tu dominio")
        print("- Hay un problema con SSL/certificados")
        print("- GPT Builder requiere autenticación")
        print()
        print("Prueba también importar manualmente:")
        print("En GPT Builder > Actions > Create new action")
        print("Y pega el schema directamente en lugar de URL")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()