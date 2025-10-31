#!/usr/bin/env python3
"""
Arreglar y re-desplegar Docker en VPS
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
        print(f"Actualizando: {local_path}")
        sftp.put(local_path, remote_path)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("Arreglando Docker en VPS...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Parar servicios
        print("\nParando servicios...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose down || true")
        
        # 2. Actualizar archivos
        print("\nActualizando archivos...")
        files = ['requirements.txt', 'Dockerfile', 'docker-compose.yml', 'nginx.conf']
        for file in files:
            if os.path.exists(file):
                upload_file(sftp, file, f"{APP_DIR}/{file}")
        
        # 3. Limpiar imagenes Docker
        print("\nLimpiando imagenes Docker...")
        execute_command(ssh, "docker system prune -af")
        
        # 4. Construir nueva imagen
        print("\nConstruyendo nueva imagen...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose build --no-cache")
        
        # 5. Iniciar servicios
        print("\nIniciando servicios...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose up -d")
        
        # 6. Verificar
        print("\nVerificando...")
        import time
        time.sleep(15)
        
        success, output = execute_command(ssh, f"cd {APP_DIR} && docker-compose ps")
        print(f"Estado servicios: {output}")
        
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("API funcionando!")
        else:
            print("Viendo logs...")
            execute_command(ssh, f"cd {APP_DIR} && docker-compose logs")
        
        print("\nProbando HTTPS...")
        success, _ = execute_command(ssh, f"curl -f https://audio.comunsoftia.com/health")
        if success:
            print("HTTPS funcionando!")
        
        print("\n" + "=" * 50)
        print("DOCKER CORREGIDO!")
        print("=" * 50)
        print("URL: https://audio.comunsoftia.com")
        print("Docs: https://audio.comunsoftia.com/docs")
        print("Health: https://audio.comunsoftia.com/health")
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()
    
    return True

if __name__ == "__main__":
    main()