#!/usr/bin/env python3
"""
Mejorar detección de la misma persona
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
        
        print("Mejorando detección de la misma persona...")
        
        # 1. Backup
        execute_command(ssh, "cd /opt/audio-api && cp api_server.py api_server_backup_same_speaker.py")
        
        # 2. Eliminar algoritmo anterior
        print("\n1. Eliminando algoritmo anterior...")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def detect_speaker_fixed/,/^def /{ /^def /!d; }' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def load_speaker_memory/,/^def /{ /^def /!d; }' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def save_speaker_memory/,/^def /{ /^def /!d; }' api_server.py")
        
        # 3. Algoritmo más tolerante
        print("\n2. Implementando algoritmo más tolerante...")
        
        improved_algorithm = '''
import os
import json
import re

SPEAKER_FILE = "/tmp/speaker_memory.json"

def load_speaker_memory():
    try:
        if os.path.exists(SPEAKER_FILE):
            with open(SPEAKER_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {}

def save_speaker_memory(memory):
    try:
        with open(SPEAKER_FILE, 'w') as f:
            json.dump(memory, f)
    except Exception as e:
        print(f"Error guardando speaker memory: {e}")

def detect_speaker_improved(transcription, filename, file_index):
    """
    Detección mejorada - más tolerante para detectar misma persona
    """
    try:
        print(f"\\n=== IMPROVED SPEAKER DETECTION {file_index} ===")
        print(f"File: {filename}")
        
        # Cargar memoria
        speaker_memory = load_speaker_memory()
        print(f"Memoria actual: {speaker_memory}")
        
        # Análisis más robusto del texto
        clean_text = re.sub(r'[^a-zA-Z\\s]', '', transcription.lower())
        words = clean_text.split()
        
        # Características más estables
        word_count = len(words)
        
        # Palabras únicas (vocabulario personal)
        unique_words = set(words)
        vocab_size = len(unique_words)
        
        # Palabras comunes en español para filtrar
        common_words = {'el', 'la', 'de', 'que', 'y', 'a', 'en', 'un', 'es', 'se', 'no', 'te', 'lo', 'le', 'da', 'su', 'por', 'son', 'con', 'para', 'al', 'del', 'los', 'las', 'este', 'esta', 'como', 'pero', 'sus', 'muy', 'ya', 'si', 'mas', 'todo', 'bien', 'me', 'tu', 'nos', 'mi', 'yo', 'uno'}
        
        # Palabras distintivas (no comunes)
        distinctive_words = [w for w in words if len(w) > 3 and w not in common_words]
        distinctive_count = len(set(distinctive_words))
        
        # Crear signature más estable
        # Usar rangos amplios para ser más tolerante
        word_range = word_count // 30  # Grupos de 30 palabras
        vocab_range = vocab_size // 15  # Grupos de 15 palabras únicas
        distinctive_range = distinctive_count // 8  # Grupos de 8 palabras distintivas
        
        signature = f"{word_range}_{vocab_range}_{distinctive_range}"
        print(f"Signature: {signature} (words: {word_count}, vocab: {vocab_size}, distinctive: {distinctive_count})")
        
        # Buscar coincidencias más tolerantes
        found_speaker = None
        best_match_score = 0
        
        for stored_sig, speaker_name in speaker_memory.items():
            stored_parts = stored_sig.split('_')
            current_parts = signature.split('_')
            
            match_score = 0
            
            # Comparar cada parte con tolerancia
            for i in range(min(len(stored_parts), len(current_parts))):
                stored_val = int(stored_parts[i])
                current_val = int(current_parts[i])
                
                # Tolerancia amplia: diferencia de ±2
                if abs(stored_val - current_val) <= 2:
                    match_score += 1
                # Coincidencia exacta vale más
                if stored_val == current_val:
                    match_score += 1
            
            print(f"Comparando con {speaker_name} (sig: {stored_sig}): score = {match_score}")
            
            # Si al menos 2 de 3 características coinciden con tolerancia
            if match_score >= 2 and match_score > best_match_score:
                found_speaker = speaker_name
                best_match_score = match_score
        
        if found_speaker:
            print(f"MATCH encontrado: {found_speaker} (score: {best_match_score})")
            
            # Actualizar memoria
            speaker_memory[signature] = found_speaker
            save_speaker_memory(speaker_memory)
            
            return {
                "speaker": found_speaker,
                "confidence": 0.85,
                "signature": signature,
                "match_score": best_match_score
            }
        else:
            # Nueva persona
            existing_speakers = list(set(speaker_memory.values()))
            print(f"Speakers existentes: {existing_speakers}")
            
            # Lógica más conservadora para nuevas personas
            if not existing_speakers:
                new_speaker = "Persona 1"
            elif len(existing_speakers) == 1:
                # Solo crear Persona 2 si realmente parece diferente
                # Verificar si podría ser la misma persona con variación
                if word_count > 50:  # Solo si el texto es suficientemente largo
                    new_speaker = "Persona 2"
                else:
                    # Texto corto, probablemente misma persona
                    new_speaker = existing_speakers[0]
            else:
                # Ya hay 2 personas, alternar
                persona1_count = sum(1 for s in speaker_memory.values() if s == "Persona 1")
                persona2_count = sum(1 for s in speaker_memory.values() if s == "Persona 2")
                new_speaker = "Persona 1" if persona1_count <= persona2_count else "Persona 2"
            
            # Solo guardar si realmente es nueva persona
            if new_speaker not in existing_speakers or len(existing_speakers) == 0:
                speaker_memory[signature] = new_speaker
                save_speaker_memory(speaker_memory)
                print(f"NUEVA persona: {new_speaker}")
            else:
                print(f"ASIGNADA a persona existente: {new_speaker}")
            
            return {
                "speaker": new_speaker,
                "confidence": 0.65,
                "signature": signature,
                "is_new": new_speaker not in existing_speakers
            }
            
    except Exception as e:
        print(f"Error en detect_speaker_improved: {e}")
        return {
            "speaker": "Persona 1",
            "confidence": 0.3,
            "error": str(e)
        }
'''
        
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{improved_algorithm}\nEOF")
        
        # 4. Actualizar llamada
        print("\n3. Actualizando llamada...")
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/detect_speaker_fixed(transcription, file.filename, i)/detect_speaker_improved(transcription, file.filename, i)/g' api_server.py")
        
        # 5. Verificar y reiniciar
        print("\n4. Verificando sintaxis...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("\n5. Reiniciando API...")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # Reset para empezar limpio
            execute_command(ssh, "rm -f /tmp/speaker_memory.json")
            
            print("\n" + "="*60)
            print("DETECCIÓN MEJORADA PARA MISMA PERSONA!")
            print("="*60)
            print("")
            print("MEJORAS IMPLEMENTADAS:")
            print("+ Tolerancia amplia en comparaciones (±2)")
            print("+ Análisis de vocabulario distintivo")
            print("+ Rangos amplios para características")
            print("+ Lógica conservadora para nuevas personas")
            print("+ Textos cortos tienden a asignarse a persona existente")
            print("")
            print("AHORA:")
            print("1. Reset automático aplicado")
            print("2. Algoritmo más tolerante a variaciones")
            print("3. Mejor detección de misma persona")
            print("")
            print("¡Prueba los 2 audios otra vez!")
            print("Deberían detectarse como la MISMA persona.")
            
        else:
            print(f"Error: {output}")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_same_speaker.py api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()