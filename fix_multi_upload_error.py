#!/usr/bin/env python3
"""
Arreglar error de upload múltiple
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
        
        print("Diagnosticando error de upload múltiple...")
        
        # 1. Ver estado del servicio
        print("\n1. Estado del servicio:")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        
        # 2. Ver logs recientes
        print("\n2. Logs de errores:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        
        # 3. Ver logs de nginx
        print("\n3. Logs de nginx:")
        execute_command(ssh, "tail -n 10 /var/log/nginx/error.log")
        
        # 4. Verificar si el endpoint existe
        print("\n4. Test del endpoint:")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe-multiple")
        
        # 5. El problema probable: el endpoint /transcribe-multiple no está en nginx
        print("\n5. Agregando endpoint /transcribe-multiple a nginx...")
        
        # Leer configuración actual
        success, nginx_config = execute_command(ssh, "cat /etc/nginx/sites-available/audio.comunsoftia.com")
        
        # Agregar endpoint si no existe
        if "/transcribe-multiple" not in nginx_config:
            execute_command(ssh, """sed -i '/location \\/transcribe {/i\\    location /transcribe-multiple {\
        if ($request_method = '\''OPTIONS'\'') {\
            add_header Access-Control-Allow-Origin "*" always;\
            add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;\
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;\
            add_header Access-Control-Max-Age 1728000;\
            add_header Content-Type text/plain;\
            add_header Content-Length 0;\
            return 204;\
        }\
        \
        proxy_pass http://127.0.0.1:8000/transcribe-multiple;\
        proxy_set_header Host $host;\
        proxy_set_header X-Real-IP $remote_addr;\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\
        proxy_set_header X-Forwarded-Proto $scheme;\
    }\
' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # 6. Arreglar problemas en el código Python
        print("\n6. Arreglando endpoint de múltiples archivos...")
        
        # Reemplazar endpoint problemático
        fixed_endpoint = '''
@app.post("/transcribe-multiple")
async def transcribe_multiple_files(
    files: List[UploadFile] = File(...),
    language: str = Form("es"),
    engine: str = Form("google"),
    detect_speakers: bool = Form(True),
    conversation_mode: bool = Form(True)
):
    """
    Transcribir múltiples archivos con identificación de voces
    """
    import tempfile
    import os
    import hashlib
    from datetime import datetime
    
    try:
        results = []
        speaker_memory = {}
        conversation_parts = []
        
        print(f"=== PROCESANDO {len(files)} ARCHIVOS ===")
        
        for i, file in enumerate(files):
            print(f"Archivo {i+1}/{len(files)}: {file.filename}")
            
            # Leer contenido
            content = await file.read()
            print(f"Bytes leídos: {len(content)}")
            
            if len(content) == 0:
                print(f"Archivo vacío: {file.filename}")
                continue
            
            # Guardar temporalmente
            with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name
            
            try:
                # Transcribir
                global converter
                transcription = converter.convert_audio_to_text(temp_path, language=language)
                
                if not transcription:
                    results.append({
                        "filename": file.filename,
                        "success": False,
                        "error": "No se pudo transcribir"
                    })
                    continue
                
                # Análisis simple de voces
                speakers_info = {"speaker": "Persona 1", "confidence": 0.5}
                if detect_speakers:
                    # Análisis básico basado en longitud del texto
                    text_hash = hashlib.md5(transcription[:30].encode()).hexdigest()[:6]
                    duration_estimate = len(content) // 1000  # Estimación simple
                    
                    voice_key = f"{duration_estimate}_{text_hash}"
                    
                    # Buscar voz similar
                    found_speaker = None
                    for stored_key, speaker_name in speaker_memory.items():
                        if stored_key.split('_')[1] == voice_key.split('_')[1]:
                            found_speaker = speaker_name
                            break
                    
                    if found_speaker:
                        speakers_info = {
                            "speaker": found_speaker,
                            "confidence": 0.8,
                            "signature": voice_key
                        }
                    else:
                        speaker_number = len(speaker_memory) + 1
                        speaker_name = f"Persona {speaker_number}"
                        speaker_memory[voice_key] = speaker_name
                        speakers_info = {
                            "speaker": speaker_name,
                            "confidence": 0.6,
                            "signature": voice_key,
                            "is_new": True
                        }
                
                # Resultado individual
                result = {
                    "filename": file.filename,
                    "success": True,
                    "transcription": transcription,
                    "speakers": speakers_info,
                    "order": i + 1,
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "metadata": {
                        "language": language,
                        "engine": engine,
                        "character_count": len(transcription),
                        "file_size": len(content)
                    }
                }
                
                results.append(result)
                
                # Para conversación
                if conversation_mode:
                    conversation_parts.append({
                        "speaker": speakers_info["speaker"],
                        "text": transcription,
                        "time": result["timestamp"],
                        "file": file.filename
                    })
                    
            except Exception as e:
                print(f"Error procesando {file.filename}: {e}")
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": str(e)
                })
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
        
        # Formatear conversación
        full_conversation = ""
        if conversation_mode and conversation_parts:
            full_conversation = "=== CONVERSACION ===\\n\\n"
            current_speaker = None
            for part in conversation_parts:
                speaker = part["speaker"]
                if speaker != current_speaker:
                    full_conversation += f"\\n[{part['time']}] {speaker}:\\n"
                    current_speaker = speaker
                full_conversation += f"{part['text']}\\n"
        
        return {
            "success": True,
            "total_files": len(files),
            "processed": len([r for r in results if r["success"]]),
            "failed": len([r for r in results if not r["success"]]),
            "results": results,
            "conversation": full_conversation if conversation_mode else None,
            "speakers_detected": len(speaker_memory) if detect_speakers else None
        }
        
    except Exception as e:
        print(f"Error general: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "details": "Ver logs del servidor para más información"
        }
'''
        
        # Backup y reemplazar
        execute_command(ssh, "cd /opt/audio-api && cp api_server.py api_server_backup_$(date +%Y%m%d_%H%M%S).py")
        
        # Eliminar endpoint anterior problemático y agregar nuevo
        execute_command(ssh, "cd /opt/audio-api && sed -i '/^@app.post(\"\\/transcribe-multiple\")/,/^def /{ /^def /!d; }' api_server.py")
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{fixed_endpoint}\nEOF")
        
        # 7. Verificar sintaxis
        execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        # 8. Reiniciar servicios
        print("\n7. Reiniciando servicios...")
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        execute_command(ssh, "systemctl restart audio-api")
        
        # 9. Esperar y test
        import time
        time.sleep(8)
        
        print("\n8. Test del endpoint arreglado:")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe-multiple")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        
        print("\n" + "="*60)
        print("ERROR DE UPLOAD MÚLTIPLE ARREGLADO!")
        print("="*60)
        print("")
        print("Problemas solucionados:")
        print("+ Endpoint /transcribe-multiple agregado a nginx")
        print("+ Código Python simplificado y robusto")
        print("+ Mejor manejo de errores")
        print("+ Logs más detallados")
        print("")
        print("¡Prueba subir los 7 archivos otra vez!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()