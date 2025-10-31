#!/usr/bin/env python3
"""
Instalacion directa sin Docker en VPS
"""

import paramiko
import time
import os

VPS_HOST = '212.224.93.149'
VPS_USER = 'root' 
VPS_PASS = 'Cornershop1!'
DOMAIN = 'audio.comunsoftia.com'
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
        print(f"OK")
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
    print("Instalacion directa en VPS (sin Docker)")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Instalar Python y dependencias
        print("\nInstalando Python y dependencias...")
        execute_command(ssh, "apt update")
        execute_command(ssh, "apt install -y python3 python3-pip python3-venv nginx ffmpeg")
        
        # 2. Crear directorio y entorno virtual
        print(f"\nCreando entorno virtual en {APP_DIR}...")
        execute_command(ssh, f"mkdir -p {APP_DIR}")
        execute_command(ssh, f"cd {APP_DIR} && python3 -m venv venv")
        
        # 3. Subir archivos
        print("\nSubiendo archivos...")
        files = ['api_server.py', 'audio_to_text.py', 'requirements.txt', 'gpt_schema.json']
        for file in files:
            if os.path.exists(file):
                upload_file(sftp, file, f"{APP_DIR}/{file}")
        
        # 4. Instalar dependencias Python
        print("\nInstalando dependencias Python...")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/pip install --upgrade pip")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/pip install fastapi uvicorn[standard] python-multipart SpeechRecognition pydub nltk")
        
        # 5. Descargar recursos NLTK
        print("\nDescargando recursos NLTK...")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -c \"import nltk; nltk.download('punkt', quiet=True)\"")
        
        # 6. Crear script de inicio
        print("\nCreando script de inicio...")
        start_script = f"""#!/bin/bash
cd {APP_DIR}
./venv/bin/python -m uvicorn api_server:app --host 0.0.0.0 --port 8000 --workers 2
"""
        execute_command(ssh, f"cat > {APP_DIR}/start.sh << 'EOF'\n{start_script}\nEOF")
        execute_command(ssh, f"chmod +x {APP_DIR}/start.sh")
        
        # 7. Configurar Nginx
        print("\nConfigurando Nginx...")
        nginx_config = f"""server {{
    listen 80;
    server_name {DOMAIN};
    
    location /.well-known/acme-challenge/ {{
        root /var/www/html;
    }}
    
    location / {{
        return 301 https://$server_name$request_uri;
    }}
}}

server {{
    listen 443 ssl http2;
    server_name {DOMAIN};

    ssl_certificate /etc/letsencrypt/live/{DOMAIN}/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/{DOMAIN}/privkey.pem;
    
    client_max_body_size 50M;
    
    location / {{
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
}}"""
        
        execute_command(ssh, f"cat > /etc/nginx/sites-available/{DOMAIN} << 'EOF'\n{nginx_config}\nEOF")
        execute_command(ssh, f"ln -sf /etc/nginx/sites-available/{DOMAIN} /etc/nginx/sites-enabled/")
        execute_command(ssh, "rm -f /etc/nginx/sites-enabled/default")
        execute_command(ssh, "nginx -t")
        execute_command(ssh, "systemctl reload nginx")
        
        # 8. Crear servicio systemd
        print("\nCreando servicio systemd...")
        service_config = f"""[Unit]
Description=Audio to Text API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={APP_DIR}
ExecStart={APP_DIR}/start.sh
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target"""
        
        execute_command(ssh, f"cat > /etc/systemd/system/audio-api.service << 'EOF'\n{service_config}\nEOF")
        execute_command(ssh, "systemctl daemon-reload")
        execute_command(ssh, "systemctl enable audio-api")
        execute_command(ssh, "systemctl start audio-api")
        
        # 9. Verificar
        print("\nVerificando instalacion...")
        time.sleep(5)
        
        success, _ = execute_command(ssh, "systemctl is-active audio-api")
        if success:
            print("Servicio API activo")
        
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("API respondiendo")
        
        success, _ = execute_command(ssh, "systemctl is-active nginx")
        if success:
            print("Nginx activo")
        
        print("\n" + "=" * 50)
        print("INSTALACION COMPLETADA!")
        print("=" * 50)
        print(f"URL: https://{DOMAIN}")
        print(f"Docs: https://{DOMAIN}/docs") 
        print(f"Health: https://{DOMAIN}/health")
        print("")
        print("Comandos utiles:")
        print("  systemctl status audio-api")
        print("  systemctl restart audio-api")
        print(f"  tail -f /var/log/syslog | grep audio-api")
        print("")
        print("Tu API esta lista para GPT!")
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()
    
    return True

if __name__ == "__main__":
    main()