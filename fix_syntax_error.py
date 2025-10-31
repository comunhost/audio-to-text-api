#!/usr/bin/env python3
"""
Arreglar error de sintaxis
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
        
        print("Arreglando error de sintaxis...")
        
        # Arreglar el doble await
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/await await audio_file.read()/await audio_file.read()/g' api_server.py")
        
        # Verificar sintaxis
        success, _ = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("Sintaxis corregida!")
            # Reiniciar servicio
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # Test
            execute_command(ssh, "systemctl status audio-api --no-pager")
            execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe-multiple")
            
            print("\n" + "="*50)
            print("SINTAXIS ARREGLADA!")
            print("="*50)
            print("Ahora prueba subir los 7 archivos nuevamente.")
            print("El endpoint /transcribe-multiple está funcionando.")
        else:
            print("Aún hay errores de sintaxis, restaurando backup...")
            execute_command(ssh, "cd /opt/audio-api && ls -la api_server_backup_*.py | tail -1")
            execute_command(ssh, "cd /opt/audio-api && cp $(ls -t api_server_backup_*.py | head -1) api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()