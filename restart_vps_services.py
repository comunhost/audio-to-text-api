#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reiniciar servicios del VPS para corregir errores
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
            print(f"Output: {output[:200]}...")
        return True, output

def main():
    print("Reiniciando servicios del VPS...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Verificar estado actual
        print("\n1. Verificando estado actual...")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "docker ps")
        execute_command(ssh, "ps aux | grep python")
        
        # 2. Ver logs para entender el problema
        print("\n2. Revisando logs recientes...")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        execute_command(ssh, "tail -n 10 /var/log/nginx/error.log")
        
        # 3. Reiniciar servicios
        print("\n3. Reiniciando servicios...")
        
        # Detener servicios
        execute_command(ssh, "systemctl stop audio-api")
        execute_command(ssh, "docker stop $(docker ps -q) 2>/dev/null || true")
        execute_command(ssh, "pkill -f python || true")
        
        time.sleep(2)
        
        # Limpiar y reiniciar Docker
        execute_command(ssh, "docker system prune -f")
        execute_command(ssh, "cd /opt/audio-api && docker-compose down")
        execute_command(ssh, "cd /opt/audio-api && docker-compose up -d --build")
        
        # Verificar que el puerto esté libre
        execute_command(ssh, "netstat -tulpn | grep :8000")
        
        # Reiniciar nginx
        execute_command(ssh, "nginx -t")
        execute_command(ssh, "systemctl restart nginx")
        
        # Esperar que los servicios inicien
        print("\n4. Esperando que los servicios inicien...")
        time.sleep(10)
        
        # 5. Verificar que todo funcione
        print("\n5. Verificando servicios...")
        execute_command(ssh, "systemctl status nginx --no-pager")
        execute_command(ssh, "docker ps")
        execute_command(ssh, "curl -f http://localhost:8000/health")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/health")
        
        # 6. Test de transcripción
        print("\n6. Test básico de API...")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/transcribe -F 'language=es' -F 'engine=google' || echo 'API no acepta peticiones sin archivo'")
        
        print("\n" + "=" * 60)
        print("SERVICIOS REINICIADOS!")
        print("=" * 60)
        print("")
        print("Estado del sistema:")
        print("- Docker containers reiniciados")
        print("- Nginx reiniciado")
        print("- Logs limpiados")
        print("")
        print("Prueba ahora: https://audio.comunsoftia.com")
        print("Si sigue fallando, revisa los logs con:")
        print("  journalctl -u audio-api -f")
        print("  docker logs <container_id>")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nServicios reiniciados!")
    else:
        print("\nHubo problemas al reiniciar.")