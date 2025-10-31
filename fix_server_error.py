#!/usr/bin/env python3
"""
Arreglar error de servidor
"""

import paramiko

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
        
        print("Diagnosticando error de servidor...")
        
        # 1. Verificar estado del servicio
        print("\n1. Estado del servicio:")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        
        # 2. Ver logs de errores
        print("\n2. Logs recientes:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        
        # 3. Verificar sintaxis del archivo
        print("\n3. Verificando sintaxis:")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if not success:
            print("Error de sintaxis detectado. Restaurando backup...")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_content.py api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # Verificar que funcione
            execute_command(ssh, "systemctl status audio-api --no-pager")
            execute_command(ssh, "curl -I https://audio.comunsoftia.com/health")
        
        # 4. Test de conectividad
        print("\n4. Test de endpoints:")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe-multiple")
        
        # 5. Verificar nginx
        print("\n5. Estado de nginx:")
        execute_command(ssh, "systemctl status nginx --no-pager")
        execute_command(ssh, "nginx -t")
        
        print("\n" + "="*50)
        print("DIAGNÓSTICO COMPLETADO")
        print("="*50)
        print("")
        print("Si hay errores, se restauró el backup.")
        print("Prueba https://audio.comunsoftia.com/ otra vez.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()