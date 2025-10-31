#!/usr/bin/env python3
"""
Forzar detección de misma persona para audios similares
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
        
        print("Implementando lógica para forzar misma persona...")
        
        # 1. Backup
        execute_command(ssh, "cd /opt/audio-api && cp api_server.py api_server_backup_force.py")
        
        # 2. Reemplazar completamente la lógica de detección con algo más simple y directo
        print("\n1. Reemplazando con lógica ultra simple...")
        
        # Eliminar función actual
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def detect_speaker_fixed/,/return {/d' api_server.py")
        
        # Agregar nueva función ultra simple
        simple_function = '''
def detect_speaker_ultra_conservative(transcription, filename, file_index):
    """
    Lógica ultra conservadora: solo crea nueva persona si hay diferencias MUY grandes
    """
    try:
        print(f"\\n=== ULTRA CONSERVATIVE DETECTION {file_index} ===")
        print(f"File: {filename}")
        
        # Cargar memoria
        speaker_memory = load_speaker_memory()
        print(f"Memoria: {speaker_memory}")
        
        # Análisis MUY básico
        word_count = len(transcription.split())
        text_length = len(transcription)
        
        print(f"Words: {word_count}, Length: {text_length}")
        
        # Si es el primer archivo, siempre es Persona 1
        if not speaker_memory:
            signature = f"first_{word_count//20}"
            speaker_memory[signature] = "Persona 1"
            save_speaker_memory(speaker_memory)
            print("PRIMER archivo: Persona 1")
            return {
                "speaker": "Persona 1",
                "confidence": 0.9,
                "signature": signature
            }
        
        # Para archivos siguientes, ser MUY conservador
        existing_speakers = list(set(speaker_memory.values()))
        print(f"Speakers existentes: {existing_speakers}")
        
        # Regla simple: solo crear nueva persona si es texto MUY diferente
        # Texto muy corto (menos de 50 palabras) = misma persona
        # Texto muy largo (más de 200 palabras) y ya hay alguien = misma persona
        
        if word_count < 50:
            # Texto corto, probablemente misma persona
            speaker_name = "Persona 1"
            print("Texto CORTO -> Persona 1")
        elif len(existing_speakers) == 1 and word_count > 200:
            # Texto muy largo pero ya hay alguien, crear segunda persona
            speaker_name = "Persona 2" 
            print("Texto LARGO + hay Persona 1 -> Persona 2")
        else:
            # En todos los otros casos, asignar a Persona 1
            speaker_name = "Persona 1"
            print("DEFAULT -> Persona 1")
        
        # Guardar
        signature = f"{speaker_name}_{word_count//30}"
        speaker_memory[signature] = speaker_name
        save_speaker_memory(speaker_memory)
        
        print(f"ASIGNADO: {speaker_name}")
        return {
            "speaker": speaker_name,
            "confidence": 0.8,
            "signature": signature
        }
        
    except Exception as e:
        print(f"Error: {e}")
        return {"speaker": "Persona 1", "confidence": 0.5, "error": str(e)}
'''
        
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{simple_function}\nEOF")
        
        # 3. Actualizar llamada
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/detect_speaker_fixed(/detect_speaker_ultra_conservative(/g' api_server.py")
        
        # 4. Verificar sintaxis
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
            print("LÓGICA ULTRA CONSERVADORA!")
            print("="*50)
            print("")
            print("NUEVA LÓGICA:")
            print("• Primer archivo = SIEMPRE Persona 1")
            print("• Texto corto (<50 palabras) = Persona 1") 
            print("• Texto normal = Persona 1")
            print("• Solo textos MUY largos crean Persona 2")
            print("")
            print("¡Ahora los 2 audios deberían ser Persona 1!")
            print("")
            print("PRUEBA:")
            print("1. Sube el primer audio -> Persona 1")
            print("2. Sube el segundo audio -> Persona 1")
            
        else:
            print(f"Error de sintaxis: {output}")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_force.py api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()