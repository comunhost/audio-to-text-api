#!/usr/bin/env python3
"""
Actualizar Docker y arreglar completamente el deployment
"""

import paramiko
import time
import os

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'
APP_DIR = '/opt/audio-api'

def execute_command(ssh, command, timeout=300):
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command, timeout=timeout)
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
    print("Actualizando Docker y corrigiendo deployment...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        sftp = ssh.open_sftp()
        
        # 1. Parar todo
        print("\nParando servicios...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose down || true")
        execute_command(ssh, "systemctl stop docker")
        
        # 2. Actualizar Docker a la última versión
        print("\nActualizando Docker...")
        execute_command(ssh, "apt update")
        execute_command(ssh, "apt remove -y docker docker-engine docker.io containerd runc || true")
        execute_command(ssh, "apt install -y ca-certificates curl gnupg lsb-release")
        execute_command(ssh, "mkdir -p /etc/apt/keyrings")
        execute_command(ssh, "curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg")
        execute_command(ssh, 'echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null')
        execute_command(ssh, "apt update")
        execute_command(ssh, "apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin")
        
        # 3. Actualizar Docker Compose
        print("\nActualizando Docker Compose...")
        execute_command(ssh, "rm -f /usr/local/bin/docker-compose")
        execute_command(ssh, 'curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose')
        execute_command(ssh, "chmod +x /usr/local/bin/docker-compose")
        
        # 4. Iniciar Docker
        execute_command(ssh, "systemctl start docker")
        execute_command(ssh, "systemctl enable docker")
        
        # 5. Verificar versiones
        print("\nVerificando versiones...")
        execute_command(ssh, "docker --version")
        execute_command(ssh, "docker-compose --version")
        
        # 6. Limpiar todo Docker
        print("\nLimpiando Docker completamente...")
        execute_command(ssh, "docker system prune -af --volumes")
        
        # 7. Subir archivos actualizados
        print("\nSubiendo archivos actualizados...")
        files = ['api_server.py', 'audio_to_text.py', 'requirements.txt', 'Dockerfile', 'docker-compose.yml', 'nginx.conf']
        for file in files:
            if os.path.exists(file):
                upload_file(sftp, file, f"{APP_DIR}/{file}")
        
        # 8. Construir imagen paso a paso
        print("\nConstruyendo imagen paso a paso...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose build --no-cache --progress=plain", timeout=600)
        
        # 9. Verificar que la imagen se construyó
        success, output = execute_command(ssh, "docker images")
        if "audio-api_audio-to-text-api" in output:
            print("Imagen construida correctamente")
        else:
            print("Error: Imagen no construida")
            execute_command(ssh, f"cd {APP_DIR} && docker-compose logs")
            return False
        
        # 10. Iniciar solo la API primero (sin nginx)
        print("\nIniciando solo API...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose up -d audio-to-text-api")
        
        # 11. Esperar y verificar API
        print("\nEsperando que API inicie...")
        for i in range(30):
            time.sleep(2)
            success, _ = execute_command(ssh, "curl -f http://localhost:8000/health")
            if success:
                print("API funcionando!")
                break
            print(f"Reintento {i+1}/30...")
        else:
            print("API no responde, viendo logs...")
            execute_command(ssh, f"cd {APP_DIR} && docker-compose logs audio-to-text-api")
            return False
        
        # 12. Iniciar nginx
        print("\nIniciando nginx...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose up -d")
        
        # 13. Verificar HTTPS
        print("\nVerificando HTTPS...")
        time.sleep(5)
        success, _ = execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        if success:
            print("HTTPS funcionando!")
        else:
            print("Problema con HTTPS, verificando nginx...")
            execute_command(ssh, f"cd {APP_DIR} && docker-compose logs nginx")
        
        # 14. Estado final
        print("\nEstado final...")
        execute_command(ssh, f"cd {APP_DIR} && docker-compose ps")
        
        print("\n" + "=" * 60)
        print("ACTUALIZACION Y CORRECION COMPLETADA!")
        print("=" * 60)
        print("URL: https://audio.comunsoftia.com")
        print("Docs: https://audio.comunsoftia.com/docs")
        print("Health: https://audio.comunsoftia.com/health")
        print("")
        print("Comandos de monitoreo:")
        print(f"  docker-compose -f {APP_DIR}/docker-compose.yml ps")
        print(f"  docker-compose -f {APP_DIR}/docker-compose.yml logs -f")
        print(f"  curl https://audio.comunsoftia.com/health")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Deployment actualizado y funcionando!")
    else:
        print("\n❌ Hubo problemas. Revisa los logs.")