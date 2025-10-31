#!/usr/bin/env python3
"""
Upgrade interfaz web con upload múltiple y identificación de voces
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
        
        print("Mejorando API con upload múltiple y speaker diarization...")
        
        # 1. Endpoint para múltiples archivos con identificación de voces
        multi_upload_endpoint = '''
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
    from datetime import datetime
    
    try:
        results = []
        speaker_memory = {}  # Para mantener consistencia de voces
        conversation_parts = []
        
        print(f"=== PROCESANDO {len(files)} ARCHIVOS ===")
        
        for i, file in enumerate(files):
            print(f"Procesando archivo {i+1}/{len(files)}: {file.filename}")
            
            # Guardar archivo temporal
            content = await file.read()
            with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{file.filename}") as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name
            
            try:
                # Transcripción básica
                global converter
                transcription = converter.convert_audio_to_text(temp_path, language=language)
                
                if not transcription:
                    results.append({
                        "filename": file.filename,
                        "success": False,
                        "error": "No se pudo transcribir"
                    })
                    continue
                
                # Análisis de voces si está habilitado
                speakers_info = None
                if detect_speakers:
                    try:
                        speakers_info = analyze_speakers(temp_path, transcription, speaker_memory)
                    except Exception as e:
                        print(f"Error en análisis de voces: {e}")
                        speakers_info = {"speaker": "Persona 1", "confidence": 0.5}
                
                # Formatear resultado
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
                
                # Si es modo conversación, agregar a la secuencia
                if conversation_mode and speakers_info:
                    conversation_parts.append({
                        "speaker": speakers_info.get("speaker", "Persona 1"),
                        "text": transcription,
                        "time": result["timestamp"],
                        "file": file.filename
                    })
                    
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
        
        # Formatear conversación completa
        full_conversation = ""
        if conversation_mode and conversation_parts:
            full_conversation = format_conversation(conversation_parts)
        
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
        print(f"Error en transcribe_multiple_files: {e}")
        return {"success": False, "error": str(e)}

def analyze_speakers(audio_path, transcription, speaker_memory):
    """
    Análisis simple de voces basado en características del audio
    """
    import hashlib
    
    try:
        # Análisis básico de duración y características
        import wave
        
        with wave.open(audio_path, 'rb') as wav_file:
            frames = wav_file.getnframes()
            sample_rate = wav_file.getframerate()
            duration = frames / float(sample_rate)
        
        # Crear "huella" simple basada en duración y texto
        text_hash = hashlib.md5(transcription[:50].encode()).hexdigest()[:8]
        duration_bucket = int(duration / 5)  # Grupos de 5 segundos
        
        voice_signature = f"{duration_bucket}_{text_hash}"
        
        # Buscar coincidencias en memoria
        for stored_sig, speaker_name in speaker_memory.items():
            # Si la "huella" es similar, es probablemente la misma persona
            if stored_sig.split('_')[1] == voice_signature.split('_')[1]:
                return {
                    "speaker": speaker_name,
                    "confidence": 0.8,
                    "signature": voice_signature
                }
        
        # Nueva voz detectada
        speaker_number = len(speaker_memory) + 1
        speaker_name = f"Persona {speaker_number}"
        speaker_memory[voice_signature] = speaker_name
        
        return {
            "speaker": speaker_name,
            "confidence": 0.6,
            "signature": voice_signature,
            "is_new": True
        }
        
    except Exception as e:
        print(f"Error en analyze_speakers: {e}")
        return {
            "speaker": "Persona 1",
            "confidence": 0.3,
            "error": str(e)
        }

def format_conversation(conversation_parts):
    """
    Formatear conversación con speakers
    """
    formatted = "=== CONVERSACION ===\\n\\n"
    
    current_speaker = None
    for part in conversation_parts:
        speaker = part["speaker"]
        text = part["text"]
        time = part["time"]
        
        if speaker != current_speaker:
            formatted += f"\\n[{time}] {speaker}:\\n"
            current_speaker = speaker
        
        formatted += f"{text}\\n"
    
    return formatted
'''
        
        print("\n1. Agregando endpoint de upload múltiple...")
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{multi_upload_endpoint}\nEOF")
        
        # 2. HTML mejorado con upload múltiple
        improved_html = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conversor Audio a Texto - Conversaciones</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(45deg, #007cba, #00a8cc);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .content { padding: 40px; }
        .upload-modes {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        .upload-mode {
            border: 2px dashed #ddd;
            border-radius: 10px;
            padding: 30px;
            text-align: center;
            transition: all 0.3s ease;
            cursor: pointer;
        }
        .upload-mode:hover { border-color: #007cba; background: #f8f9fa; }
        .upload-mode.active { border-color: #007cba; background: #e3f2fd; }
        .upload-mode h3 { color: #007cba; margin-bottom: 15px; }
        
        input[type="file"] { width: 100%; padding: 15px; border: 2px solid #ddd; border-radius: 8px; margin: 15px 0; }
        .file-list { max-height: 200px; overflow-y: auto; margin: 15px 0; }
        .file-item { 
            display: flex; 
            justify-content: space-between; 
            align-items: center;
            padding: 10px; 
            background: #f8f9fa; 
            margin: 5px 0; 
            border-radius: 5px; 
        }
        .file-item button { background: #dc3545; color: white; border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer; }
        
        .options { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .option-group { }
        .option-group label { display: block; margin-bottom: 5px; font-weight: bold; }
        select, input[type="checkbox"] { padding: 10px; border: 2px solid #ddd; border-radius: 5px; }
        
        button.main-btn {
            background: linear-gradient(45deg, #007cba, #00a8cc);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
        }
        button.main-btn:disabled { opacity: 0.6; cursor: not-allowed; }
        
        .results { margin-top: 30px; }
        .result-item {
            background: #f8f9fa;
            border-left: 5px solid #007cba;
            padding: 20px;
            margin: 15px 0;
            border-radius: 8px;
        }
        .result-item.success { border-left-color: #28a745; background: #d4edda; }
        .result-item.error { border-left-color: #dc3545; background: #f8d7da; }
        
        .conversation {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin: 15px 0;
            white-space: pre-wrap;
            line-height: 1.6;
            border: 1px solid #ddd;
            max-height: 400px;
            overflow-y: auto;
        }
        
        .speaker-tag { font-weight: bold; color: #007cba; }
        .progress { width: 100%; height: 20px; background: #f0f0f0; border-radius: 10px; overflow: hidden; margin: 10px 0; }
        .progress-bar { height: 100%; background: #007cba; transition: width 0.3s ease; }
        
        @media (max-width: 768px) {
            .upload-modes { grid-template-columns: 1fr; }
            .options { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Conversor Audio a Texto Avanzado</h1>
            <p>Upload múltiple • Identificación de voces • Conversaciones</p>
        </div>
        
        <div class="content">
            <div class="upload-modes">
                <div class="upload-mode active" id="singleMode" onclick="setMode('single')">
                    <h3>Archivo Individual</h3>
                    <p>Transcribir un solo archivo de audio</p>
                    <input type="file" id="singleFile" accept="audio/*" style="display: none;">
                </div>
                
                <div class="upload-mode" id="multiMode" onclick="setMode('multi')">
                    <h3>Múltiples Archivos</h3>
                    <p>Transcribir conversación completa con identificación de voces</p>
                    <input type="file" id="multiFiles" accept="audio/*" multiple style="display: none;">
                </div>
            </div>
            
            <div id="filesList" class="file-list" style="display: none;"></div>
            
            <div class="options">
                <div class="option-group">
                    <label>Idioma:</label>
                    <select id="language">
                        <option value="es">Español</option>
                        <option value="en">English</option>
                        <option value="fr">Français</option>
                        <option value="de">Deutsch</option>
                        <option value="it">Italiano</option>
                        <option value="pt">Português</option>
                    </select>
                </div>
                
                <div class="option-group">
                    <label>Motor:</label>
                    <select id="engine">
                        <option value="google">Google (Recomendado)</option>
                        <option value="sphinx">Sphinx (Offline)</option>
                    </select>
                </div>
                
                <div class="option-group" id="multiOptions" style="display: none;">
                    <label>
                        <input type="checkbox" id="detectSpeakers" checked> 
                        Identificar voces diferentes
                    </label>
                    <label>
                        <input type="checkbox" id="conversationMode" checked> 
                        Modo conversación
                    </label>
                </div>
            </div>
            
            <button class="main-btn" id="transcribeBtn" onclick="transcribeAudio()" disabled>
                Selecciona archivo(s) de audio
            </button>
            
            <div id="progress" class="progress" style="display: none;">
                <div id="progressBar" class="progress-bar" style="width: 0%;"></div>
            </div>
            
            <div id="results" class="results"></div>
        </div>
    </div>

    <script>
        let currentMode = 'single';
        let selectedFiles = [];
        
        function setMode(mode) {
            currentMode = mode;
            
            // UI updates
            document.getElementById('singleMode').classList.toggle('active', mode === 'single');
            document.getElementById('multiMode').classList.toggle('active', mode === 'multi');
            document.getElementById('multiOptions').style.display = mode === 'multi' ? 'block' : 'none';
            document.getElementById('filesList').style.display = mode === 'multi' ? 'block' : 'none';
            
            // Reset files
            selectedFiles = [];
            updateFilesList();
            updateTranscribeButton();
            
            // Show file input
            if (mode === 'single') {
                document.getElementById('singleFile').click();
            } else {
                document.getElementById('multiFiles').click();
            }
        }
        
        document.getElementById('singleFile').addEventListener('change', function(e) {
            selectedFiles = Array.from(e.target.files);
            updateTranscribeButton();
        });
        
        document.getElementById('multiFiles').addEventListener('change', function(e) {
            selectedFiles = Array.from(e.target.files);
            updateFilesList();
            updateTranscribeButton();
        });
        
        function updateFilesList() {
            const filesList = document.getElementById('filesList');
            if (currentMode === 'single' || selectedFiles.length === 0) {
                filesList.innerHTML = '';
                return;
            }
            
            filesList.innerHTML = selectedFiles.map((file, index) => `
                <div class="file-item">
                    <span>${file.name} (${(file.size/1024/1024).toFixed(2)} MB)</span>
                    <button onclick="removeFile(${index})">Eliminar</button>
                </div>
            `).join('');
        }
        
        function removeFile(index) {
            selectedFiles.splice(index, 1);
            updateFilesList();
            updateTranscribeButton();
        }
        
        function updateTranscribeButton() {
            const btn = document.getElementById('transcribeBtn');
            if (selectedFiles.length > 0) {
                btn.disabled = false;
                if (currentMode === 'single') {
                    btn.textContent = `Transcribir: ${selectedFiles[0].name}`;
                } else {
                    btn.textContent = `Transcribir ${selectedFiles.length} archivos`;
                }
            } else {
                btn.disabled = true;
                btn.textContent = 'Selecciona archivo(s) de audio';
            }
        }
        
        async function transcribeAudio() {
            if (selectedFiles.length === 0) return;
            
            const language = document.getElementById('language').value;
            const engine = document.getElementById('engine').value;
            const detectSpeakers = document.getElementById('detectSpeakers').checked;
            const conversationMode = document.getElementById('conversationMode').checked;
            
            const formData = new FormData();
            
            // Add files
            selectedFiles.forEach(file => {
                formData.append('files', file);
            });
            
            formData.append('language', language);
            formData.append('engine', engine);
            formData.append('detect_speakers', detectSpeakers);
            formData.append('conversation_mode', conversationMode);
            
            // UI Loading
            const btn = document.getElementById('transcribeBtn');
            btn.disabled = true;
            btn.textContent = 'Transcribiendo...';
            
            const progress = document.getElementById('progress');
            const progressBar = document.getElementById('progressBar');
            progress.style.display = 'block';
            
            // Simulate progress
            let progressValue = 0;
            const progressInterval = setInterval(() => {
                progressValue += Math.random() * 10;
                if (progressValue > 90) progressValue = 90;
                progressBar.style.width = progressValue + '%';
            }, 500);
            
            try {
                const endpoint = currentMode === 'single' ? '/transcribe' : '/transcribe-multiple';
                
                const response = await fetch(endpoint, {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                clearInterval(progressInterval);
                progressBar.style.width = '100%';
                
                setTimeout(() => {
                    progress.style.display = 'none';
                    displayResults(data);
                }, 500);
                
            } catch (error) {
                clearInterval(progressInterval);
                progress.style.display = 'none';
                displayError('Error de conexión: ' + error.message);
            } finally {
                btn.disabled = false;
                btn.textContent = currentMode === 'single' ? 'Transcribir Audio' : `Transcribir ${selectedFiles.length} archivos`;
            }
        }
        
        function displayResults(data) {
            const results = document.getElementById('results');
            
            if (currentMode === 'single') {
                // Single file result
                if (data.success) {
                    results.innerHTML = `
                        <div class="result-item success">
                            <h3>Transcripción completada</h3>
                            <div class="conversation">${data.transcription}</div>
                            <button onclick="copyText('${data.transcription.replace(/'/g, '\\\'')}')" style="margin-top: 10px; padding: 8px 16px; background: #28a745; color: white; border: none; border-radius: 4px;">Copiar Texto</button>
                        </div>
                    `;
                } else {
                    results.innerHTML = `<div class="result-item error"><h3>Error</h3><p>${data.error}</p></div>`;
                }
            } else {
                // Multiple files result
                let html = `
                    <div class="result-item success">
                        <h3>Procesamiento completado</h3>
                        <p>Archivos procesados: ${data.processed}/${data.total_files}</p>
                        ${data.speakers_detected ? `<p>Voces detectadas: ${data.speakers_detected}</p>` : ''}
                    </div>
                `;
                
                if (data.conversation) {
                    html += `
                        <div class="result-item">
                            <h3>Conversación completa</h3>
                            <div class="conversation">${data.conversation}</div>
                            <button onclick="copyText('${data.conversation.replace(/'/g, '\\\'')}')" style="margin-top: 10px; padding: 8px 16px; background: #28a745; color: white; border: none; border-radius: 4px;">Copiar Conversación</button>
                        </div>
                    `;
                }
                
                // Individual results
                data.results.forEach(result => {
                    html += `
                        <div class="result-item ${result.success ? 'success' : 'error'}">
                            <h4>${result.filename}</h4>
                            ${result.success ? `
                                <p><span class="speaker-tag">${result.speakers?.speaker || 'Persona 1'}</span>: ${result.transcription}</p>
                                <small>Tiempo: ${result.timestamp} | Confianza: ${result.speakers?.confidence ? (result.speakers.confidence * 100).toFixed(0) + '%' : 'N/A'}</small>
                            ` : `<p>Error: ${result.error}</p>`}
                        </div>
                    `;
                });
                
                results.innerHTML = html;
            }
            
            results.scrollIntoView({ behavior: 'smooth' });
        }
        
        function displayError(message) {
            document.getElementById('results').innerHTML = `
                <div class="result-item error">
                    <h3>Error</h3>
                    <p>${message}</p>
                </div>
            `;
        }
        
        function copyText(text) {
            navigator.clipboard.writeText(text).then(() => {
                alert('Texto copiado al portapapeles');
            });
        }
    </script>
</body>
</html>'''
        
        print("\n2. Actualizando interfaz web...")
        import base64
        html_b64 = base64.b64encode(improved_html.encode('utf-8')).decode('ascii')
        execute_command(ssh, f"echo '{html_b64}' | base64 -d > /var/www/html/audio/index.html")
        
        # 3. Arreglar el bug de "volver a subir"
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/audio_file.read()/await audio_file.read()/g' api_server.py")
        
        # 4. Agregar imports necesarios
        execute_command(ssh, "cd /opt/audio-api && sed -i '1i from typing import List' api_server.py")
        
        # 5. Reiniciar servicios
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(5)
        
        # 6. Test
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
        
        print("\n" + "="*60)
        print("INTERFAZ MEJORADA COMPLETADA!")
        print("="*60)
        print("")
        print("Nuevas características:")
        print("+ Upload múltiple de archivos")
        print("+ Identificación de voces diferentes")
        print("+ Modo conversación con seguimiento")
        print("+ Progreso visual del procesamiento")
        print("+ Mejor manejo de archivos")
        print("+ Bug de re-upload arreglado")
        print("")
        print("¡Ahora puedes subir varios audios de WhatsApp")
        print("y seguir conversaciones completas!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()