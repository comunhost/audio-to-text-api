#!/usr/bin/env python3
"""
Script de despliegue simplificado para VPS
"""

import paramiko
import time
import os
import sys

# Configuracion del VPS
VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'
VPS_PORT = 22

DOMAIN = 'audio.comunsoftia.com'
APP_DIR = '/opt/audio-api'

def execute_command(ssh, command):
    """Ejecutar comando en el servidor VPS"""
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    
    if exit_status != 0:
        print(f"Error: {error}")
        return False, error
    else:
        print(f"OK: {output[:100]}...")
        return True, output

def upload_file(sftp, local_path, remote_path):
    """Subir archivo al servidor"""
    try:
        print(f"Subiendo: {local_path} -> {remote_path}")
        sftp.put(local_path, remote_path)
        return True
    except Exception as e:
        print(f"Error subiendo {local_path}: {e}")
        return False

def main():
    print("Iniciando despliegue en VPS...")
    print(f"Servidor: {VPS_HOST}")
    print(f"Dominio: {DOMAIN}")
    print("-" * 50)
    
    # Conectar al VPS
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("Conectando al VPS...")
        ssh.connect(
            hostname=VPS_HOST,
            username=VPS_USER,
            password=VPS_PASS,
            port=VPS_PORT,
            timeout=30
        )
        print("Conexion establecida")
        
        sftp = ssh.open_sftp()
        
        # 1. Actualizar sistema
        print("\nActualizando sistema...")
        execute_command(ssh, "apt update")
        
        # 2. Instalar Docker
        print("\nInstalando Docker...")
        success, _ = execute_command(ssh, "docker --version")
        if not success:
            execute_command(ssh, "curl -fsSL https://get.docker.com -o get-docker.sh")
            execute_command(ssh, "sh get-docker.sh")
            execute_command(ssh, "systemctl enable docker && systemctl start docker")
        
        # 3. Instalar Docker Compose
        print("\nInstalando Docker Compose...")
        success, _ = execute_command(ssh, "docker-compose --version")
        if not success:
            execute_command(ssh, 'curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose')
            execute_command(ssh, "chmod +x /usr/local/bin/docker-compose")
        
        # 4. Instalar dependencias
        print("\nInstalando dependencias...")
        execute_command(ssh, "apt install -y curl wget git certbot ufw")
        
        # 5. Configurar firewall
        print("\nConfigurando firewall...")
        execute_command(ssh, "ufw allow ssh")
        execute_command(ssh, "ufw allow 80") 
        execute_command(ssh, "ufw allow 443")
        execute_command(ssh, "echo 'y' | ufw enable")
        
        # 6. Crear directorio
        print(f"\nCreando directorio {APP_DIR}...")
        execute_command(ssh, f"mkdir -p {APP_DIR}")
        execute_command(ssh, f"mkdir -p {APP_DIR}/logs")
        
        # 7. Subir archivos principales
        print("\nSubiendo archivos...")
        files_to_upload = [
            'api_server.py',
            'audio_to_text.py', 
            'requirements.txt',
            'Dockerfile',
            'docker-compose.yml',
            'nginx.conf',
            'gpt_schema.json'
        ]
        
        for file in files_to_upload:
            if os.path.exists(file):
                upload_file(sftp, file, f"{APP_DIR}/{file}")
        
        # 8. Dar permisos
        print("\nConfigurando permisos...")
        execute_command(ssh, f"chmod +x {APP_DIR}/*.py")
        
        # 9. Obtener SSL
        print(f"\nConfigurando SSL para {DOMAIN}...")
        success, _ = execute_command(ssh, f"test -f /etc/letsencrypt/live/{DOMAIN}/fullchain.pem")
        if not success:
            execute_command(ssh, "systemctl stop nginx 2>/dev/null || true")
            ssl_cmd = f"certbot certonly --standalone --email admin@comunsoftia.com --agree-tos --no-eff-email -d {DOMAIN}"
            execute_command(ssh, ssl_cmd)
        
        # 10. Construir Docker
        print("\nConstruyendo imagen Docker...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose build")
        
        # 11. Iniciar servicios
        print("\nIniciando servicios...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose up -d")
        
        # 12. Verificar
        print("\nVerificando servicios...")
        time.sleep(10)
        
        success, output = execute_command(ssh, f"cd {APP_DIR} && docker-compose ps")
        if "Up" in output:
            print("Servicios OK")
        
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("API OK")
        
        print("\n" + "=" * 50)
        print("DESPLIEGUE COMPLETADO!")
        print("=" * 50)
        print(f"URL: https://{DOMAIN}")
        print(f"Docs: https://{DOMAIN}/docs")
        print(f"Health: https://{DOMAIN}/health")
        print("")
        print("Para GPT usa: https://audio.comunsoftia.com")
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    finally:
        ssh.close()
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)