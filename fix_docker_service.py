#!/usr/bin/env python3
"""
Arreglar servicio Docker en VPS
"""

import paramiko
import time

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'

def execute_command(ssh, command):
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    
    print(f"Exit code: {exit_status}")
    if output:
        print(f"Output: {output[:200]}...")
    if error:
        print(f"Error: {error[:200]}...")
    
    return exit_status == 0, output

def main():
    print("Arreglando Docker service...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Verificar estado de Docker
        print("\nVerificando estado de Docker...")
        execute_command(ssh, "systemctl status docker")
        
        # 2. Verificar logs de Docker
        print("\nLogs de Docker...")
        execute_command(ssh, "journalctl -xeu docker.service --no-pager -l")
        
        # 3. Reiniciar Docker completamente
        print("\nReiniciando Docker...")
        execute_command(ssh, "systemctl stop docker.socket")
        execute_command(ssh, "systemctl stop docker")
        execute_command(ssh, "rm -rf /var/lib/docker/network")
        execute_command(ssh, "systemctl start docker")
        
        # 4. Si no funciona, reinstalar Docker
        success, _ = execute_command(ssh, "systemctl is-active docker")
        if not success:
            print("\nReinstalando Docker...")
            execute_command(ssh, "apt purge -y docker-ce docker-ce-cli containerd.io")
            execute_command(ssh, "rm -rf /var/lib/docker")
            execute_command(ssh, "apt update")
            execute_command(ssh, "apt install -y docker.io")
            execute_command(ssh, "systemctl start docker")
            execute_command(ssh, "systemctl enable docker")
        
        # 5. Verificar funcionamiento
        print("\nVerificando Docker...")
        success, _ = execute_command(ssh, "docker --version")
        if success:
            print("Docker funcionando!")
            
            # Ejecutar test
            success, _ = execute_command(ssh, "docker run hello-world")
            if success:
                print("Docker test OK!")
            
            # Actualizar docker-compose.yml (sin version)
            print("\nActualizando docker-compose.yml...")
            compose_content = """services:
  audio-to-text-api:
    build: .
    container_name: audio-api
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - PORT=8000
      - PYTHONUNBUFFERED=1
    volumes:
      - ./logs:/app/logs
    networks:
      - audio-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    container_name: audio-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - audio-to-text-api
    networks:
      - audio-network

networks:
  audio-network:
    driver: bridge"""
            
            execute_command(ssh, f"cat > /opt/audio-api/docker-compose.yml << 'EOF'\n{compose_content}\nEOF")
            
            # Construir e iniciar
            print("\nConstruyendo e iniciando servicios...")
            execute_command(ssh, "cd /opt/audio-api && docker-compose build")
            execute_command(ssh, "cd /opt/audio-api && docker-compose up -d")
            
            # Verificar
            time.sleep(10)
            execute_command(ssh, "cd /opt/audio-api && docker-compose ps")
            execute_command(ssh, "curl http://localhost:8000/health")
            
        else:
            print("Docker sigue fallando")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()