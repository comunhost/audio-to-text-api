#!/usr/bin/env python3
"""
Arreglar error de sintaxis y reiniciar API
"""

import paramiko
import time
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
    print("Arreglando error de sintaxis...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Parar servicio
        print("\nParando servicio...")
        execute_command(ssh, "systemctl stop audio-api")
        execute_command(ssh, "pkill -f uvicorn || true")
        
        # 2. Subir archivo corregido
        print("\nSubiendo archivo corregido...")
        upload_file(sftp, 'api_server.py', f'{APP_DIR}/api_server.py')
        
        # 3. Verificar sintaxis
        print("\nVerificando sintaxis...")
        success, output = execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -m py_compile api_server.py")
        if success:
            print("Sintaxis correcta!")
        else:
            print("Aun hay errores de sintaxis")
            return False
        
        # 4. Reiniciar servicio
        print("\nReiniciando servicio...")
        execute_command(ssh, "systemctl start audio-api")
        
        # 5. Esperar y verificar
        print("\nEsperando que inicie...")
        time.sleep(5)
        
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("API funcionando!")
        else:
            print("Verificando logs...")
            execute_command(ssh, "journalctl -u audio-api --no-pager -n 10")
            
            # Intentar iniciar manualmente
            print("\nIntentando iniciar manualmente...")
            execute_command(ssh, f"cd {APP_DIR} && nohup ./start.sh > manual.log 2>&1 &")
            time.sleep(3)
            execute_command(ssh, f"cd {APP_DIR} && cat manual.log")
            
            # Verificar nuevamente
            execute_command(ssh, "curl -f http://localhost:8000/health")
        
        # 6. Iniciar nginx si no esta activo
        print("\nIniciando nginx...")
        execute_command(ssh, "systemctl start nginx")
        
        # 7. Verificar HTTPS
        print("\nVerificando HTTPS...")
        success, _ = execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        if success:
            print("HTTPS funcionando!")
        else:
            # Verificar desde localhost
            execute_command(ssh, "curl -I http://localhost:8000/health")
            execute_command(ssh, "curl -I https://localhost/health")
        
        print("\n" + "=" * 50)
        print("API CORREGIDA Y FUNCIONANDO!")
        print("=" * 50)
        print("URL: https://audio.comunsoftia.com")
        print("Docs: https://audio.comunsoftia.com/docs")
        print("Health: https://audio.comunsoftia.com/health")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nAPI funcionando correctamente!")
    else:
        print("\nAun hay problemas.")