#!/usr/bin/env python3
"""
Debuggear y arreglar la API
"""

import paramiko
import time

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
    
    print(f"Exit code: {exit_status}")
    if output:
        print(f"Output: {output}")
    if error:
        print(f"Error: {error}")
    
    return exit_status == 0, output

def main():
    print("Debuggeando y arreglando API...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Ver logs del servicio
        print("\nLogs del servicio audio-api:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 50")
        
        # 2. Ver estado del servicio
        print("\nEstado del servicio:")
        execute_command(ssh, "systemctl status audio-api")
        
        # 3. Verificar procesos
        print("\nProcesos relacionados:")
        execute_command(ssh, "ps aux | grep -E '(uvicorn|python|audio)'")
        
        # 4. Verificar puertos
        print("\nPuertos abiertos:")
        execute_command(ssh, "netstat -tlnp | grep :8000")
        
        # 5. Intentar ejecutar manualmente
        print("\nEjecutando manualmente para ver errores:")
        execute_command(ssh, f"cd {APP_DIR} && ls -la")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python --version")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -c 'import fastapi; print(\"FastAPI OK\")'")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -c 'import api_server; print(\"API server import OK\")'")
        
        # 6. Intentar iniciar manualmente
        print("\nIniciando manualmente...")
        execute_command(ssh, "systemctl stop audio-api")
        
        # Ejecutar en background y ver output
        print("\nEjecutando API en background...")
        stdin, stdout, stderr = ssh.exec_command(f"cd {APP_DIR} && nohup ./start.sh > api.log 2>&1 &")
        time.sleep(3)
        
        # Ver log
        execute_command(ssh, f"cd {APP_DIR} && cat api.log")
        
        # Verificar si funciona
        execute_command(ssh, "curl http://localhost:8000/health")
        
        # 7. Iniciar nginx
        print("\nIniciando nginx...")
        execute_command(ssh, "systemctl start nginx")
        execute_command(ssh, "systemctl status nginx")
        
        # 8. Verificar configuracion nginx
        print("\nVerificando nginx...")
        execute_command(ssh, "nginx -t")
        
        # 9. Test final
        print("\nTest final...")
        execute_command(ssh, "curl -I http://localhost:8000/health")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/health")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()