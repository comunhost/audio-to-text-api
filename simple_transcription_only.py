#!/usr/bin/env python3
"""
Simplificar a solo transcripción - método directo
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
        
        print("Simplificando a solo transcripción...")
        
        # Método simple: solo cambiar los parámetros para deshabilitar speakers
        print("\n1. Deshabilitando detección de speakers por defecto...")
        
        # Cambiar el valor por defecto de detect_speakers a False
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/detect_speakers: bool = Form(True)/detect_speakers: bool = Form(False)/g' api_server.py")
        
        # Cambiar también conversation_mode por defecto
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/conversation_mode: bool = Form(True)/conversation_mode: bool = Form(False)/g' api_server.py")
        
        # 2. Verificar y reiniciar
        print("\n2. Reiniciando servicio...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
            
            print("\n" + "="*50)
            print("TRANSCRIPCIÓN SIMPLE ACTIVADA")
            print("="*50)
            print("")
            print("CAMBIOS:")
            print("✓ detect_speakers = False por defecto")
            print("✓ conversation_mode = False por defecto") 
            print("✓ Solo transcripción pura")
            print("")
            print("RESULTADO:")
            print("- Sin detección de speakers")
            print("- Sin numeración de personas")
            print("- Solo texto transcrito limpio")
            print("")
            print("¡Prueba https://audio.comunsoftia.com/!")
            
        else:
            print(f"Error: {output}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()