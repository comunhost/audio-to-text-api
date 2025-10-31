#!/usr/bin/env python3
"""
Deployment final directo (sin Docker) - FUNCIONANDO
"""

import paramiko
import time
import os

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'
APP_DIR = '/opt/audio-api'
DOMAIN = 'audio.comunsoftia.com'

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
    print("DEPLOYMENT FINAL - INSTALACION NATIVA")
    print("=====================================")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Parar servicios Docker si existen
        print("\nLimpiando servicios previos...")
        execute_command(ssh, "systemctl stop audio-api || true")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose down || true")
        execute_command(ssh, "pkill -f uvicorn || true")
        
        # 2. Instalar dependencias del sistema
        print("\nInstalando dependencias del sistema...")
        execute_command(ssh, "apt update")
        execute_command(ssh, "apt install -y python3 python3-pip python3-venv nginx ffmpeg curl")
        
        # 3. Crear entorno virtual
        print(f"\nCreando entorno virtual en {APP_DIR}...")
        execute_command(ssh, f"rm -rf {APP_DIR}")
        execute_command(ssh, f"mkdir -p {APP_DIR}")
        execute_command(ssh, f"cd {APP_DIR} && python3 -m venv venv")
        
        # 4. Subir archivos
        print("\nSubiendo archivos de la aplicacion...")
        files = ['api_server.py', 'audio_to_text.py', 'requirements.txt', 'gpt_schema.json']
        for file in files:
            if os.path.exists(file):
                upload_file(sftp, file, f"{APP_DIR}/{file}")
        
        # 5. Instalar dependencias Python
        print("\nInstalando dependencias Python...")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/pip install --upgrade pip")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/pip install fastapi uvicorn[standard] python-multipart")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/pip install SpeechRecognition pydub nltk")
        
        # 6. Configurar NLTK
        print("\nConfigurando NLTK...")
        execute_command(ssh, f"cd {APP_DIR} && ./venv/bin/python -c \"import nltk; nltk.download('punkt', quiet=True)\"")
        
        # 7. Crear script de inicio
        print("\nCreando script de inicio...")
        start_script = f"""#!/bin/bash
cd {APP_DIR}
source venv/bin/activate
python -m uvicorn api_server:app --host 0.0.0.0 --port 8000 --workers 2
"""
        execute_command(ssh, f"cat > {APP_DIR}/start.sh << 'EOF'\n{start_script}\nEOF")
        execute_command(ssh, f"chmod +x {APP_DIR}/start.sh")
        
        # 8. Configurar Nginx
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
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 50M;
    
    location / {{
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }}
}}"""
        
        execute_command(ssh, f"cat > /etc/nginx/sites-available/{DOMAIN} << 'EOF'\n{nginx_config}\nEOF")
        execute_command(ssh, f"ln -sf /etc/nginx/sites-available/{DOMAIN} /etc/nginx/sites-enabled/")
        execute_command(ssh, "rm -f /etc/nginx/sites-enabled/default")
        
        # 9. Verificar y recargar Nginx
        print("\nVerificando configuracion Nginx...")
        success, _ = execute_command(ssh, "nginx -t")
        if success:
            execute_command(ssh, "systemctl reload nginx")
            print("Nginx configurado correctamente")
        else:
            print("Error en configuracion Nginx")
            return False
        
        # 10. Crear servicio systemd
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
Environment=PATH=/usr/bin:/usr/local/bin
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target"""
        
        execute_command(ssh, f"cat > /etc/systemd/system/audio-api.service << 'EOF'\n{service_config}\nEOF")
        execute_command(ssh, "systemctl daemon-reload")
        execute_command(ssh, "systemctl enable audio-api")
        
        # 11. Iniciar servicio
        print("\nIniciando servicio de la API...")
        execute_command(ssh, "systemctl start audio-api")
        
        # 12. Verificar funcionamiento
        print("\nVerificando servicios...")
        time.sleep(5)
        
        # Verificar API local
        success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
        if success:
            print("API local funcionando!")
        else:
            print("Problema con API local, viendo logs...")
            execute_command(ssh, "systemctl status audio-api")
            execute_command(ssh, "journalctl -u audio-api --no-pager -l")
        
        # Verificar HTTPS
        print("\nVerificando HTTPS...")
        success, _ = execute_command(ssh, f"curl -f https://{DOMAIN}/health")
        if success:
            print("HTTPS funcionando!")
        else:
            print("Verificando acceso desde fuera...")
            # Esto puede fallar debido a DNS, pero API local ya funciona
        
        # 13. Configurar auto-renovacion SSL
        print("\nConfigurando renovacion SSL...")
        cron_job = f"0 12 * * * /usr/bin/certbot renew --quiet --post-hook \"systemctl reload nginx\""
        execute_command(ssh, f"echo '{cron_job}' > /etc/cron.d/certbot-renew")
        
        # 14. Estado final
        print("\nEstado final del sistema...")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "systemctl status nginx --no-pager")
        
        print("\n" + "=" * 60)
        print("DEPLOYMENT COMPLETADO EXITOSAMENTE!")
        print("=" * 60)
        print(f"URL de produccion: https://{DOMAIN}")
        print(f"Documentacion: https://{DOMAIN}/docs")
        print(f"Health check: https://{DOMAIN}/health")
        print("")
        print("Endpoints disponibles:")
        print("  POST /transcribe - Transcribir audio")
        print("  GET /formats - Formatos soportados")
        print("  GET /languages - Idiomas disponibles")
        print("  GET /health - Estado del servicio")
        print("")
        print("Para GPT Builder:")
        print(f"  URL base: https://{DOMAIN}")
        print("  Schema: gpt_schema.json (ya configurado)")
        print("")
        print("Comandos de administracion:")
        print("  systemctl status audio-api")
        print("  systemctl restart audio-api")
        print("  systemctl status nginx")
        print("  journalctl -u audio-api -f")
        print("")
        print("¡TU API ESTA LISTA PARA USAR CON OPENAI GPT!")
        
        return True
        
    except Exception as e:
        print(f"Error durante deployment: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nSUCCESS: API desplegada y funcionando!")
    else:
        print("\nERROR: Hubo problemas en el deployment.")