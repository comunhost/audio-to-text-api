#!/usr/bin/env python3
"""
Diagnosticar y arreglar error del servidor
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
        
        print("Diagnosticando error del servidor...")
        
        # 1. Ver estado del servicio
        print("\n1. Estado del servicio API:")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        
        # 2. Ver logs de errores
        print("\n2. Logs de errores recientes:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 30")
        
        # 3. Verificar sintaxis del archivo Python
        print("\n3. Verificando sintaxis del archivo:")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if not success:
            print("ERROR DE SINTAXIS DETECTADO!")
            print(f"Detalles: {output}")
            
            # Restaurar backup funcional
            print("\n4. Restaurando backup funcional...")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_intelligent.py api_server.py")
            
            # Verificar que el backup funcione
            success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
            
            if success:
                print("Backup restaurado correctamente")
            else:
                print("Backup también tiene errores, usando versión simple...")
                # Usar backup más básico
                execute_command(ssh, "cd /opt/audio-api && cp $(ls -t api_server_backup_*.py | head -1) api_server.py")
        
        # 5. Reiniciar servicio
        print("\n5. Reiniciando servicio...")
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(8)
        
        # 6. Verificar que esté funcionando
        print("\n6. Verificando funcionamiento:")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        
        # 7. Test de endpoints
        print("\n7. Testing endpoints:")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/health")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe-multiple")
        
        # 8. Verificar nginx
        print("\n8. Verificando nginx:")
        execute_command(ssh, "systemctl status nginx --no-pager")
        execute_command(ssh, "nginx -t")
        
        print("\n" + "="*50)
        print("DIAGNÓSTICO COMPLETADO")
        print("="*50)
        print("")
        print("Si había errores de sintaxis, se restauró backup.")
        print("El servidor debería estar funcionando ahora.")
        print("")
        print("Prueba otra vez:")
        print("https://audio.comunsoftia.com/")
        
    except Exception as e:
        print(f"Error de conexión: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()