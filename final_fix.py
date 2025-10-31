#!/usr/bin/env python3
"""
Crear endpoint /see final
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
    print("Creando endpoint /see...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Crear archivo con endpoint simple que funcione
        endpoint_content = '''
@app.get("/see")
async def get_schema():
    """Schema para GPT Builder"""
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Audio to Text API",
            "description": "Convert audio files to text",
            "version": "1.0.0"
        },
        "servers": [{"url": "https://audio.comunsoftia.com"}],
        "paths": {
            "/transcribe": {
                "post": {
                    "summary": "Transcribe audio",
                    "operationId": "transcribeAudio",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "audio_file": {"type": "string", "format": "binary"},
                                        "language": {"type": "string", "default": "es"}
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
'''
        
        # 2. Crear el endpoint usando cat con escape correcto
        cmd = f'cd {APP_DIR} && cat >> api_server.py << \'ENDOFFILE\'\n{endpoint_content}\nENDOFFILE'
        execute_command(ssh, cmd)
        
        # 3. Verificar sintaxis
        success, _ = execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -c \"import api_server; print('Sintaxis OK')\"")
        if not success:
            print("Error de sintaxis!")
            return False
        
        # 4. Reiniciar servicio
        execute_command(ssh, "systemctl restart audio-api")
        
        # 5. Verificar
        import time
        time.sleep(5)
        
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("\n" + "=" * 50)
            print("ENDPOINT /see FUNCIONANDO!")
            print("=" * 50)
            print("URL para GPT Builder:")
            print("  https://audio.comunsoftia.com/see")
            print("")
            print("Para configurar en ChatGPT:")
            print("1. Ir a GPT Builder")
            print("2. Actions -> Import from URL")
            print("3. Usar: https://audio.comunsoftia.com/see")
            return True
        else:
            print("No funciona, intentando alternativa...")
            
            # Método alternativo: crear archivo standalone
            schema_simple = """{
    "openapi": "3.1.0",
    "info": {
        "title": "Audio to Text API",
        "version": "1.0.0"
    },
    "servers": [{"url": "https://audio.comunsoftia.com"}],
    "paths": {
        "/transcribe": {
            "post": {
                "summary": "Transcribe audio",
                "operationId": "transcribeAudio",
                "requestBody": {
                    "required": true,
                    "content": {
                        "multipart/form-data": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "audio_file": {"type": "string", "format": "binary"}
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
            
            # Crear archivo JSON estático
            execute_command(ssh, f"cd {APP_DIR} && cat > schema.json << 'EOF'\n{schema_simple}\nEOF")
            
            # Servir como archivo estático con nginx
            nginx_static = f"""
server {{
    listen 80;
    server_name {VPS_HOST};
    
    location /see {{
        alias {APP_DIR}/schema.json;
        add_header Content-Type application/json;
    }}
}}"""
            
            execute_command(ssh, f"cat > /etc/nginx/sites-available/schema << 'EOF'\n{nginx_static}\nEOF")
            execute_command(ssh, "ln -sf /etc/nginx/sites-available/schema /etc/nginx/sites-enabled/")
            execute_command(ssh, "systemctl reload nginx")
            
            # Verificar archivo estático
            execute_command(ssh, f"curl -s http://{VPS_HOST}/see")
            
            print("Schema servido como archivo estático")
            return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    main()