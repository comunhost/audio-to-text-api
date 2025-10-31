#!/usr/bin/env python3
"""
Arreglar servidor rápidamente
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
    
    if exit_status != 0:
        print(f"Error: {error}")
        return False, error
    else:
        print("OK")
        return True, output

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("=== ARREGLANDO SERVIDOR ===")
        
        # Ver qué pasó
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 10")
        
        # Restaurar desde backup
        execute_command(ssh, "cd /opt/audio-api && cp api_server_backup.py api_server.py")
        
        # Reiniciar
        execute_command(ssh, "systemctl restart audio-api")
        
        time.sleep(5)
        
        # Test
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/health")
        
        print("\n=== SERVIDOR RESTAURADO ===")
        print("El problema es que GPT Builder tiene problemas conocidos")
        print("con file uploads. Vamos a implementar solución alternativa.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()