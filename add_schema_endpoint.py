#!/usr/bin/env python3
"""
Agregar endpoint para schema GPT
"""

import paramiko
import os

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

def upload_file(sftp, local_path, remote_path):
    try:
        print(f"Subiendo: {local_path}")
        sftp.put(local_path, remote_path)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("Agregando endpoint para schema GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Subir schema JSON al servidor
        print("\nSubiendo gpt_schema.json...")
        upload_file(sftp, 'gpt_schema.json', f'{APP_DIR}/gpt_schema.json')
        
        # 2. Agregar endpoint al api_server.py
        print("\nAgregando endpoint /gpt-schema...")
        
        # Leer el archivo actual
        with open('api_server.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Agregar imports necesarios
        if 'from fastapi.responses import JSONResponse' not in content:
            content = content.replace(
                'from fastapi.responses import JSONResponse',
                'from fastapi.responses import JSONResponse'
            )
            if 'import json' not in content:
                content = content.replace(
                    'import logging',
                    'import logging\nimport json'
                )
        
        # Agregar endpoint antes de @app.post("/transcribe")
        new_endpoint = '''
@app.get("/see")
async def get_gpt_schema():
    """Schema para GPT Builder de OpenAI (endpoint oculto)."""
    try:
        with open("gpt_schema.json", "r", encoding="utf-8") as f:
            schema = json.load(f)
        return schema
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error loading schema: {str(e)}"}
        )
'''
        
        # Insertar antes del endpoint /transcribe
        if '@app.get("/see")' not in content:
            content = content.replace(
                '@app.post("/transcribe")',
                new_endpoint + '\n@app.post("/transcribe")'
            )
        
        # Guardar archivo modificado
        with open('api_server_updated.py', 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 3. Subir archivo actualizado
        print("\nSubiendo api_server actualizado...")
        upload_file(sftp, 'api_server_updated.py', f'{APP_DIR}/api_server.py')
        
        # 4. Reiniciar servicio
        print("\nReiniciando servicio...")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 5. Verificar endpoints
        print("\nVerificando nuevos endpoints...")
        import time
        time.sleep(3)
        
        execute_command(ssh, "curl -f https://audio.comunsoftia.com/see")
        
        print("\n" + "=" * 60)
        print("ENDPOINT OCULTO PARA GPT AGREGADO!")
        print("=" * 60)
        print("URL para GPT Builder:")
        print("  https://audio.comunsoftia.com/see")
        print("")
        print("Como usar en GPT Builder:")
        print("1. Crear nuevo GPT")
        print("2. En 'Configure' -> 'Actions'")
        print("3. Seleccionar 'Import from URL'")
        print("4. Usar: https://audio.comunsoftia.com/see")
        print("5. Confirmar y listo!")
        print("")
        print("El schema esta oculto en /see para mayor privacidad.")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nSchema endpoints agregados correctamente!")
    else:
        print("\nHubo problemas agregando endpoints.")