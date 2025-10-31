#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de despliegue automatizado para VPS
Usa paramiko para conectar y configurar el servidor
"""

import paramiko
import time
import os
import sys
from pathlib import Path

# Configurar encoding para Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Configuración del VPS
VPS_CONFIG = {
    'host': '212.224.93.149',
    'username': 'root',
    'password': 'Cornershop1!',
    'port': 22
}

DOMAIN = 'audio.comunsoftia.com'
APP_DIR = '/opt/audio-api'

def execute_command(ssh, command, wait=True):
    """Ejecutar comando en el servidor VPS"""
    print(f"🔄 Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    
    if wait:
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')
        
        if exit_status != 0:
            print(f"❌ Error: {error}")
            return False, error
        else:
            print(f"✅ Completado: {output[:100]}...")
            return True, output
    
    return True, ""

def upload_file(sftp, local_path, remote_path):
    """Subir archivo al servidor"""
    try:
        print(f"📤 Subiendo: {local_path} → {remote_path}")
        sftp.put(local_path, remote_path)
        return True
    except Exception as e:
        print(f"❌ Error subiendo {local_path}: {e}")
        return False

def upload_directory(sftp, ssh, local_dir, remote_dir):
    """Subir directorio completo al servidor"""
    
    # Crear directorio remoto
    execute_command(ssh, f"mkdir -p {remote_dir}")
    
    # Obtener lista de archivos locales
    for root, dirs, files in os.walk(local_dir):
        # Crear subdirectorios en el servidor
        rel_path = os.path.relpath(root, local_dir)
        if rel_path != '.':
            remote_subdir = f"{remote_dir}/{rel_path}".replace('\\', '/')
            execute_command(ssh, f"mkdir -p {remote_subdir}")
        
        # Subir archivos
        for file in files:
            local_file = os.path.join(root, file)
            rel_file_path = os.path.relpath(local_file, local_dir).replace('\\', '/')
            remote_file = f"{remote_dir}/{rel_file_path}"
            
            # Excluir ciertos archivos
            exclude_patterns = ['.git', '__pycache__', '.pyc', 'ffmpeg.exe', 'build', 'dist']
            if any(pattern in local_file for pattern in exclude_patterns):
                continue
                
            upload_file(sftp, local_file, remote_file)

def deploy_to_vps():
    """Función principal de despliegue"""
    
    print("🚀 Iniciando despliegue en VPS...")
    print(f"🌐 Servidor: {VPS_CONFIG['host']}")
    print(f"🌍 Dominio: {DOMAIN}")
    print("-" * 50)
    
    # Conectar al VPS
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("🔐 Conectando al VPS...")
        ssh.connect(
            hostname=VPS_CONFIG['host'],
            username=VPS_CONFIG['username'],
            password=VPS_CONFIG['password'],
            port=VPS_CONFIG['port'],
            timeout=30
        )
        print("✅ Conexión establecida")
        
        # Crear cliente SFTP
        sftp = ssh.open_sftp()
        
        # 1. Actualizar sistema
        print("\n📦 Actualizando sistema...")
        execute_command(ssh, "apt update && apt upgrade -y")
        
        # 2. Instalar Docker si no existe
        print("\n🐳 Instalando Docker...")
        success, _ = execute_command(ssh, "docker --version")
        if not success:
            execute_command(ssh, "curl -fsSL https://get.docker.com -o get-docker.sh")
            execute_command(ssh, "sh get-docker.sh")
            execute_command(ssh, "systemctl enable docker && systemctl start docker")
            execute_command(ssh, "rm get-docker.sh")
        else:
            print("✅ Docker ya instalado")
        
        # 3. Instalar Docker Compose
        print("\n🔧 Instalando Docker Compose...")
        success, _ = execute_command(ssh, "docker-compose --version")
        if not success:
            execute_command(ssh, 'curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose')
            execute_command(ssh, "chmod +x /usr/local/bin/docker-compose")
        else:
            print("✅ Docker Compose ya instalado")
        
        # 4. Instalar otras dependencias
        print("\n📋 Instalando dependencias...")
        execute_command(ssh, "apt install -y curl wget git certbot python3-certbot-nginx ufw")
        
        # 5. Configurar firewall
        print("\n🔥 Configurando firewall...")
        execute_command(ssh, "ufw allow ssh")
        execute_command(ssh, "ufw allow 80")
        execute_command(ssh, "ufw allow 443")
        execute_command(ssh, "echo 'y' | ufw enable")
        
        # 6. Crear directorio de aplicación y subir archivos
        print(f"\n📁 Creando directorio {APP_DIR}...")
        execute_command(ssh, f"mkdir -p {APP_DIR}")
        execute_command(ssh, f"mkdir -p {APP_DIR}/logs")
        
        # 7. Subir archivos del proyecto
        print("\n📤 Subiendo archivos del proyecto...")
        current_dir = os.getcwd()
        upload_directory(sftp, ssh, current_dir, APP_DIR)
        
        # 8. Dar permisos de ejecución
        print("\n🔑 Configurando permisos...")
        execute_command(ssh, f"chmod +x {APP_DIR}/deploy.sh")
        execute_command(ssh, f"chmod +x {APP_DIR}/*.py")
        
        # 9. Obtener certificado SSL
        print(f"\n🔒 Configurando SSL para {DOMAIN}...")
        
        # Verificar si el certificado ya existe
        success, _ = execute_command(ssh, f"test -f /etc/letsencrypt/live/{DOMAIN}/fullchain.pem")
        if not success:
            # Detener nginx si está corriendo
            execute_command(ssh, "systemctl stop nginx 2>/dev/null || true")
            execute_command(ssh, "docker stop $(docker ps -q) 2>/dev/null || true")
            
            # Obtener certificado SSL
            ssl_command = f"""certbot certonly --standalone \
                --preferred-challenges http \
                --email admin@comunsoftia.com \
                --agree-tos \
                --no-eff-email \
                -d {DOMAIN}"""
            execute_command(ssh, ssl_command)
        else:
            print("✅ Certificado SSL ya existe")
        
        # 10. Construir y ejecutar Docker
        print("\n🐳 Construyendo imagen Docker...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose build")
        
        print("\n🚀 Iniciando servicios...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose up -d")
        
        # 11. Configurar auto-inicio
        print("\n⚙️ Configurando auto-inicio...")
        systemd_service = f"""[Unit]
Description=Audio to Text API
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory={APP_DIR}
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target"""
        
        # Crear archivo de servicio
        execute_command(ssh, f"cat > /etc/systemd/system/audio-api.service << 'EOF'\n{systemd_service}\nEOF")
        execute_command(ssh, "systemctl daemon-reload")
        execute_command(ssh, "systemctl enable audio-api.service")
        
        # 12. Configurar renovación SSL automática
        print("\n🔄 Configurando renovación SSL automática...")
        cron_job = f"0 12 * * * /usr/bin/certbot renew --quiet --post-hook \"docker-compose -f {APP_DIR}/docker-compose.yml restart nginx\""
        execute_command(ssh, f"echo '{cron_job}' > /etc/cron.d/certbot-renew")
        
        # 13. Verificar funcionamiento
        print("\n🔍 Verificando servicios...")
        time.sleep(10)
        
        success, output = execute_command(ssh, f"cd {APP_DIR} && docker-compose ps")
        if "Up" in output:
            print("✅ Servicios ejecutándose correctamente")
        else:
            print("⚠️ Verificar estado de servicios")
        
        # Verificar API
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("✅ API respondiendo correctamente")
        else:
            print("⚠️ API no responde en localhost")
        
        print("\n" + "=" * 60)
        print("🎉 ¡DESPLIEGUE COMPLETADO!")
        print("=" * 60)
        print(f"🌐 URL de la API: https://{DOMAIN}")
        print(f"📚 Documentación: https://{DOMAIN}/docs")
        print(f"🔍 Health Check: https://{DOMAIN}/health")
        print("")
        print("📋 Comandos útiles en el VPS:")
        print(f"  Ver logs: cd {APP_DIR} && docker-compose logs -f")
        print(f"  Reiniciar: cd {APP_DIR} && docker-compose restart")
        print(f"  Estado: cd {APP_DIR} && docker-compose ps")
        print("")
        print("🤖 Para usar con GPT:")
        print(f"  URL base: https://{DOMAIN}")
        print("  Archivo schema: gpt_schema.json")
        print("")
        print("✅ Tu API está lista para usar con OpenAI GPT!")
        
    except Exception as e:
        print(f"❌ Error durante el despliegue: {e}")
        return False
    
    finally:
        ssh.close()
        print("\n🔐 Conexión cerrada")
    
    return True

if __name__ == "__main__":
    # Verificar que paramiko esté instalado
    try:
        import paramiko
    except ImportError:
        print("❌ Paramiko no está instalado")
        print("💡 Instalar con: pip install paramiko")
        exit(1)
    
    # Ejecutar despliegue
    success = deploy_to_vps()
    
    if success:
        print("\n🎯 ¡Despliegue exitoso!")
        print("🔗 Configura tu GPT con: https://audio.comunsoftia.com")
    else:
        print("\n❌ Despliegue falló. Revisa los logs.")
        exit(1)