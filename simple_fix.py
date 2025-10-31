#!/usr/bin/env python3
"""
Agregar endpoint /see de forma simple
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
    print("Agregando endpoint /see simple...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Ver estado actual
        print("\nVerificando estado actual...")
        execute_command(ssh, f"cd {APP_DIR} && ls -la")
        
        # 2. Crear archivo con endpoint simple
        endpoint_code = '''@app.get("/see")
async def get_schema():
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
    }'''
        
        # 3. Hacer backup
        execute_command(ssh, f"cd {APP_DIR} && cp api_server.py api_server_backup.py")
        
        # 4. Insertar endpoint después de health check
        print("\nInsertando endpoint /see...")
        
        # Usar python para editar el archivo
        edit_script = f'''
import re

# Leer archivo
with open("{APP_DIR}/api_server.py", "r") as f:
    content = f.read()

# Insertar endpoint después de health_check
if "@app.get(\\"/see\\")" not in content:
    pattern = r"(@app\\.get\\(\\"/health\\"\\)[^@]*return[^}]*})"
    replacement = r"\\1\\n\\n{endpoint_code}"
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Escribir archivo
    with open("{APP_DIR}/api_server.py", "w") as f:
        f.write(content)
    
    print("Endpoint agregado")
else:
    print("Endpoint ya existe")
'''
        
        # Crear script temporal
        execute_command(ssh, f"cat > {APP_DIR}/edit.py << 'EOF'\n{edit_script}\nEOF")
        
        # Método más directo: agregar al final del archivo antes de la función main
        print("\nAgregando endpoint directamente...")
        execute_command(ssh, f'''cd {APP_DIR} && cat >> api_server.py << 'EOF'

@app.get("/see")
async def get_schema():
    return {{
        "openapi": "3.1.0",
        "info": {{
            "title": "Audio to Text API",
            "description": "Convert audio files to text",
            "version": "1.0.0"
        }},
        "servers": [{{"url": "https://audio.comunsoftia.com"}}],
        "paths": {{
            "/transcribe": {{
                "post": {{
                    "summary": "Transcribe audio",
                    "operationId": "transcribeAudio",
                    "requestBody": {{
                        "required": True,
                        "content": {{
                            "multipart/form-data": {{
                                "schema": {{
                                    "type": "object",
                                    "properties": {{
                                        "audio_file": {{"type": "string", "format": "binary"}},
                                        "language": {{"type": "string", "default": "es"}}
                                    }},
                                    "required": ["audio_file"]
                                }}
                            }}
                        }}
                    }},
                    "responses": {{
                        "200": {{
                            "description": "Success",
                            "content": {{
                                "application/json": {{
                                    "schema": {{
                                        "type": "object",
                                        "properties": {{
                                            "success": {{"type": "boolean"}},
                                            "transcription": {{"type": "string"}}
                                        }}
                                    }}
                                }}
                            }}
                        }}
                    }}
                }}
            }}
        }}
    }}
EOF''')
        
        # 5. Verificar sintaxis
        print("\nVerificando sintaxis...")
        success, _ = execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -m py_compile api_server.py")
        if not success:
            print("Error de sintaxis, restaurando backup...")
            execute_command(ssh, f"cd {APP_DIR} && cp api_server_backup.py api_server.py")
            return False
        
        # 6. Reiniciar servicio
        print("\nReiniciando servicio...")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 7. Verificar endpoint
        print("\nVerificando endpoint...")
        import time
        time.sleep(5)
        
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("Endpoint /see funcionando!")
            print("\n" + "=" * 50)
            print("ENDPOINT /see CREADO EXITOSAMENTE!")
            print("=" * 50)
            print("URL para GPT Builder:")
            print("  https://audio.comunsoftia.com/see")
            return True
        else:
            print("Endpoint no funciona, viendo logs...")
            execute_command(ssh, "journalctl -u audio-api --no-pager -n 10")
            return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nEndpoint /see listo para GPT Builder!")
    else:
        print("\nHubo problemas con el endpoint.")