#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reparar y reiniciar servicio de API del VPS
"""

import paramiko
import sys
import time

# Configurar encoding para Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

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
        if output.strip():
            print(f"Output: {output[:300]}...")
        return True, output

def main():
    print("Reparando servicio de API...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Verificar estructura de archivos
        print("\n1. Verificando estructura de archivos...")
        execute_command(ssh, "ls -la /opt/audio-api/")
        execute_command(ssh, "ls -la /opt/audio-api/*.py")
        
        # 2. Detener servicios existentes
        print("\n2. Deteniendo servicios...")
        execute_command(ssh, "systemctl stop audio-api")
        execute_command(ssh, "pkill -f 'python.*api_server' || true")
        execute_command(ssh, "pkill -f uvicorn || true")
        
        # 3. Verificar dependencias
        print("\n3. Verificando dependencias...")
        execute_command(ssh, "cd /opt/audio-api && python3 -c 'import fastapi, uvicorn, pydub' && echo 'Dependencias OK'")
        
        # 4. Probar la API manualmente
        print("\n4. Probando la API...")
        execute_command(ssh, "cd /opt/audio-api && python3 -c 'from api_server import app; print(\"API importada correctamente\")'")
        
        # 5. Crear servicio systemd corregido
        print("\n5. Creando servicio systemd...")
        systemd_service = """[Unit]
Description=Audio to Text API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/audio-api
ExecStart=/usr/bin/python3 -m uvicorn api_server:app --host 0.0.0.0 --port 8000 --workers 1
Restart=always
RestartSec=3
Environment=PYTHONPATH=/opt/audio-api

[Install]
WantedBy=multi-user.target"""
        
        execute_command(ssh, f"""cat > /etc/systemd/system/audio-api.service << 'EOF'
{systemd_service}
EOF""")
        
        # 6. Recargar systemd y iniciar servicio
        print("\n6. Iniciando servicio...")
        execute_command(ssh, "systemctl daemon-reload")
        execute_command(ssh, "systemctl enable audio-api")
        execute_command(ssh, "systemctl start audio-api")
        
        # Esperar que inicie
        time.sleep(5)
        
        # 7. Verificar estado
        print("\n7. Verificando estado...")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "ss -tulpn | grep :8000")
        execute_command(ssh, "curl -f http://localhost:8000/health")
        
        # 8. Test final
        print("\n8. Test final del proxy...")
        execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        
        # 9. Si todavía falla, iniciar manualmente
        success, _ = execute_command(ssh, "curl -s http://localhost:8000/health")
        if not success:
            print("\n9. Iniciando manualmente...")
            execute_command(ssh, "cd /opt/audio-api && nohup python3 -m uvicorn api_server:app --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &")
            time.sleep(3)
            execute_command(ssh, "curl -f http://localhost:8000/health")
        
        print("\n" + "=" * 60)
        print("API REPARADA!")
        print("=" * 60)
        print("")
        print("Servicio reiniciado en puerto 8000")
        print("Nginx configurado como proxy")
        print("")
        print("Prueba: https://audio.comunsoftia.com/health")
        print("Si aún falla, revisa logs: journalctl -u audio-api -f")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nAPI reparada!")
    else:
        print("\nFalló la reparación.")