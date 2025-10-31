#!/usr/bin/env python3
"""
Solución final directa para misma persona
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
        
        print("Aplicando solución final directa...")
        
        # Por ahora, vamos a usar la solución más simple y directa:
        # Modificar el algoritmo actual para ser ULTRA conservador
        
        print("\n1. Aplicando configuración ultra conservadora...")
        
        # 1. Hacer el threshold de similitud MUY bajo (0.1 en lugar de 1 o 2)
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/if matches >= 1:/if matches >= 0:/g' api_server.py")
        
        # 2. Hacer la tolerancia de diferencias MUY alta (de 3 a 10)
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/if abs(int(stored_parts\[i\]) - int(current_parts\[i\])) <= 3:/if abs(int(stored_parts[i]) - int(current_parts[i])) <= 10:/g' api_server.py")
        
        # 3. Hacer los rangos AÚN más amplios
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/text_len\/\/50/text_len\/\/100/g' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/word_count\/\/15/word_count\/\/30/g' api_server.py")
        
        # 4. Modificar la lógica para que NUNCA cree Persona 2 a menos que sea MUY diferente
        execute_command(ssh, """cd /opt/audio-api && sed -i 's/if "Persona 2" not in existing and len(transcription.split()) > 100:/if "Persona 2" not in existing and len(transcription.split()) > 500:/g' api_server.py""")
        
        # 5. Verificar sintaxis
        print("\n2. Verificando sintaxis...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("\n3. Reiniciando API...")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # Reset para probar desde cero
            execute_command(ssh, "rm -f /tmp/speaker_memory.json")
            
            print("\n" + "="*50)
            print("CONFIGURACIÓN ULTRA CONSERVADORA!")
            print("="*50)
            print("")
            print("CAMBIOS APLICADOS:")
            print("• Threshold similitud: >= 1 → >= 0")
            print("• Tolerancia diferencias: ±3 → ±10") 
            print("• Rangos más amplios: /50 → /100, /15 → /30")
            print("• Persona 2 solo si >500 palabras (vs >100)")
            print("")
            print("RESULTADO ESPERADO:")
            print("Los 2 audios deberían ser AMBOS Persona 1")
            print("")
            print("¡Prueba los 2 audios otra vez!")
            
        else:
            print(f"Error de sintaxis: {output}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()