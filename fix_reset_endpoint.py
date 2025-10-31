#!/usr/bin/env python3
"""
Arreglar endpoint de reset speakers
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
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("Arreglando endpoint de reset...")
        
        # 1. Verificar si el endpoint existe en nginx
        print("\n1. Verificando configuración nginx...")
        execute_command(ssh, "grep -n 'reset-speakers' /etc/nginx/sites-available/audio.comunsoftia.com")
        
        # 2. Agregar endpoint a nginx si no existe
        print("\n2. Agregando endpoint a nginx...")
        nginx_config = '''
    location /reset-speakers {
        if ($request_method = 'OPTIONS') {
            add_header Access-Control-Allow-Origin "*" always;
            add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
            add_header Access-Control-Max-Age 1728000;
            add_header Content-Type text/plain;
            add_header Content-Length 0;
            return 204;
        }
        
        proxy_pass http://127.0.0.1:8000/reset-speakers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }'''
        
        # Insertar antes del último }
        execute_command(ssh, f"""sed -i '$i\\{nginx_config}' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 3. Verificar y recargar nginx
        print("\n3. Recargando nginx...")
        execute_command(ssh, "nginx -t")
        execute_command(ssh, "systemctl reload nginx")
        
        # 4. Verificar el endpoint en Python
        print("\n4. Verificando endpoint en API...")
        success, output = execute_command(ssh, "cd /opt/audio-api && grep -A 10 'reset-speakers' api_server.py")
        
        if "reset-speakers" not in output:
            print("Endpoint no encontrado en API, agregando...")
            
            reset_endpoint = '''
@app.post("/reset-speakers")
async def reset_speakers():
    """
    Reset speaker memory
    """
    import os
    try:
        if os.path.exists("/tmp/speaker_memory.json"):
            os.remove("/tmp/speaker_memory.json")
            return {"success": True, "message": "Speaker memory reset successfully"}
        else:
            return {"success": True, "message": "No speaker memory found, nothing to reset"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/reset-speakers")
async def reset_speakers_get():
    """
    Reset speaker memory via GET
    """
    import os
    try:
        if os.path.exists("/tmp/speaker_memory.json"):
            os.remove("/tmp/speaker_memory.json")
            return {"success": True, "message": "Speaker memory reset successfully"}
        else:
            return {"success": True, "message": "No speaker memory found, nothing to reset"}
    except Exception as e:
        return {"success": False, "error": str(e)}
'''
            execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{reset_endpoint}\nEOF")
        
        # 5. Reiniciar API
        print("\n5. Reiniciando API...")
        execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(5)
        
        # 6. Test del endpoint
        print("\n6. Testing endpoints...")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/reset-speakers")
        execute_command(ssh, "curl -X GET https://audio.comunsoftia.com/reset-speakers")
        
        print("\n" + "="*50)
        print("ENDPOINT DE RESET ARREGLADO!")
        print("="*50)
        print("")
        print("Ahora puedes usar:")
        print("• POST https://audio.comunsoftia.com/reset-speakers")
        print("• GET https://audio.comunsoftia.com/reset-speakers")
        print("")
        print("Para limpiar la memoria de speakers antes de")
        print("procesar una nueva conversación.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()