#!/usr/bin/env python3
"""
Arreglo simple para detectar misma persona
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
        
        print("Arreglando detección de misma persona - versión simple...")
        
        # Solución más directa: simplificar el algoritmo actual para ser más tolerante
        print("\n1. Modificando tolerancia del algoritmo actual...")
        
        # Cambiar el threshold de coincidencia de 2 a 1 (más tolerante)
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/if matches >= 2:/if matches >= 1:/g' api_server.py")
        
        # Cambiar la tolerancia de diferencia de 1 a 3 (más tolerante)
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/if abs(int(stored_parts\[i\]) - int(current_parts\[i\])) <= 1:/if abs(int(stored_parts[i]) - int(current_parts[i])) <= 3:/g' api_server.py")
        
        # Cambiar rangos para ser más amplios
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/text_len\/\/20/text_len\/\/50/g' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/word_count\/\/5/word_count\/\/15/g' api_server.py")
        
        print("\n2. Verificando sintaxis...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("\n3. Reiniciando API...")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # Reset para empezar limpio
            execute_command(ssh, "rm -f /tmp/speaker_memory.json")
            
            print("\n" + "="*50)
            print("TOLERANCIA MEJORADA!")
            print("="*50)
            print("")
            print("CAMBIOS:")
            print("+ Tolerancia de diferencias: ±1 → ±3")
            print("+ Threshold de coincidencia: 2 → 1")
            print("+ Rangos más amplios para signatures")
            print("+ Reset automático aplicado")
            print("")
            print("¡Prueba los 2 audios de la misma persona!")
            print("Ahora deberían detectarse como Persona 1.")
            
        else:
            print(f"Error: {output}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()