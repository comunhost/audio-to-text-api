#!/usr/bin/env python3
"""
Eliminar detección de speakers - solo transcripción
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
        
        print("Eliminando detección de speakers - solo transcripción...")
        
        # 1. Backup final
        execute_command(ssh, "cd /opt/audio-api && cp api_server.py api_server_backup_no_speakers.py")
        
        # 2. Modificar el endpoint para eliminar speaker detection
        print("\n1. Eliminando lógica de speakers...")
        
        # Reemplazar toda la sección de speaker detection con simple transcripción
        execute_command(ssh, """cd /opt/audio-api && sed -i '/# Análisis simple de voces/,/speakers_info = {/c\\
                # Solo transcripción, sin detección de speakers\\
                speakers_info = None' api_server.py""")
        
        # Eliminar condición de detect_speakers
        execute_command(ssh, "cd /opt/audio-api && sed -i '/if detect_speakers:/,/speakers_info = {/d' api_server.py")
        
        # Limpiar referencias a speakers en el resultado
        execute_command(ssh, """cd /opt/audio-api && sed -i 's/"speakers": speakers_info,/"speakers": None,/g' api_server.py""")
        
        # Limpiar conversación para que no use speakers
        execute_command(ssh, """cd /opt/audio-api && sed -i '/conversation_parts.append/,/})/c\\
                    conversation_parts.append({\\
                        "text": transcription,\\
                        "time": result["timestamp"],\\
                        "file": file.filename\\
                    })' api_server.py""")
        
        # Actualizar formato de conversación
        execute_command(ssh, """cd /opt/audio-api && sed -i '/full_conversation = "=== CONVERSACION ===/,/full_conversation += f"{part.*text.*}"/c\\
            full_conversation = "=== CONVERSACION ===\\\\n\\\\n"\\
            for i, part in enumerate(conversation_parts):\\
                full_conversation += f"[{part[\\"time\\"]}.{i+1}] {part[\\"text\\"]}"' api_server.py""")
        
        # 3. Eliminar todas las funciones de speaker detection
        print("\n2. Eliminando funciones de speakers...")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def detect_speaker_/,/^$/d' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def load_speaker_/,/^$/d' api_server.py")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/def save_speaker_/,/^$/d' api_server.py")
        
        # 4. Simplificar interfaz web para eliminar opciones de speakers
        print("\n3. Actualizando interfaz web...")
        
        # Leer HTML actual y modificarlo
        success, html_content = execute_command(ssh, "cat /var/www/html/audio/index.html")
        
        if success:
            # Crear HTML simplificado sin opciones de speakers
            simple_html = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conversor Audio a Texto</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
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
        
        input[type="file"] { 
            width: 100%; 
            padding: 15px; 
            border: 2px solid #ddd; 
            border-radius: 8px; 
            margin: 15px 0; 
        }
        
        .options { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
            gap: 20px; 
            margin: 20px 0; 
        }
        .option-group label { 
            display: block; 
            margin-bottom: 5px; 
            font-weight: bold; 
        }
        select { 
            padding: 10px; 
            border: 2px solid #ddd; 
            border-radius: 5px; 
            width: 100%;
        }
        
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
        
        .progress { 
            width: 100%; 
            height: 20px; 
            background: #f0f0f0; 
            border-radius: 10px; 
            overflow: hidden; 
            margin: 10px 0; 
            display: none;
        }
        .progress-bar { 
            height: 100%; 
            background: #007cba; 
            transition: width 0.3s ease; 
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Conversor Audio a Texto</h1>
            <p>Transcripción simple y directa</p>
        </div>
        
        <div class="content">
            <input type="file" id="audioFiles" accept="audio/*" multiple>
            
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
            </div>
            
            <button class="main-btn" id="transcribeBtn" onclick="transcribeAudio()" disabled>
                Selecciona archivo(s) de audio
            </button>
            
            <div id="progress" class="progress">
                <div id="progressBar" class="progress-bar" style="width: 0%;"></div>
            </div>
            
            <div id="results" class="results"></div>
        </div>
    </div>

    <script>
        let selectedFiles = [];
        
        document.getElementById('audioFiles').addEventListener('change', function(e) {
            selectedFiles = Array.from(e.target.files);
            updateButton();
        });
        
        function updateButton() {
            const btn = document.getElementById('transcribeBtn');
            if (selectedFiles.length > 0) {
                btn.disabled = false;
                btn.textContent = selectedFiles.length === 1 ? 
                    `Transcribir: ${selectedFiles[0].name}` : 
                    `Transcribir ${selectedFiles.length} archivos`;
            } else {
                btn.disabled = true;
                btn.textContent = 'Selecciona archivo(s) de audio';
            }
        }
        
        async function transcribeAudio() {
            if (selectedFiles.length === 0) return;
            
            const language = document.getElementById('language').value;
            const engine = document.getElementById('engine').value;
            
            const formData = new FormData();
            selectedFiles.forEach(file => {
                formData.append('files', file);
            });
            formData.append('language', language);
            formData.append('engine', engine);
            formData.append('detect_speakers', false);
            formData.append('conversation_mode', true);
            
            // UI Loading
            const btn = document.getElementById('transcribeBtn');
            btn.disabled = true;
            btn.textContent = 'Transcribiendo...';
            
            const progress = document.getElementById('progress');
            const progressBar = document.getElementById('progressBar');
            progress.style.display = 'block';
            
            // Progress simulation
            let progressValue = 0;
            const progressInterval = setInterval(() => {
                progressValue += Math.random() * 10;
                if (progressValue > 90) progressValue = 90;
                progressBar.style.width = progressValue + '%';
            }, 500);
            
            try {
                const endpoint = selectedFiles.length === 1 ? '/transcribe' : '/transcribe-multiple';
                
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
                updateButton();
            }
        }
        
        function displayResults(data) {
            const results = document.getElementById('results');
            
            if (selectedFiles.length === 1) {
                // Single file
                if (data.success) {
                    results.innerHTML = `
                        <div class="result-item success">
                            <h3>Transcripción completada</h3>
                            <div class="conversation">${data.transcription}</div>
                            <button onclick="copyText('${data.transcription.replace(/'/g, '\\\\\\'')}')">Copiar Texto</button>
                        </div>
                    `;
                } else {
                    results.innerHTML = `<div class="result-item error"><h3>Error</h3><p>${data.error}</p></div>`;
                }
            } else {
                // Multiple files
                let html = `
                    <div class="result-item success">
                        <h3>Transcripción completada</h3>
                        <p>Archivos procesados: ${data.processed}/${data.total_files}</p>
                    </div>
                `;
                
                if (data.conversation) {
                    html += `
                        <div class="result-item">
                            <h3>Transcripción completa</h3>
                            <div class="conversation">${data.conversation}</div>
                            <button onclick="copyText('${data.conversation.replace(/'/g, '\\\\\\'')}')">Copiar Todo</button>
                        </div>
                    `;
                }
                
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
            
            # Escribir HTML simplificado
            import base64
            html_b64 = base64.b64encode(simple_html.encode('utf-8')).decode('ascii')
            execute_command(ssh, f"echo '{html_b64}' | base64 -d > /var/www/html/audio/index.html")
        
        # 5. Verificar sintaxis y reiniciar
        print("\n4. Verificando y reiniciando...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
            
            print("\n" + "="*50)
            print("DETECCIÓN DE SPEAKERS ELIMINADA")
            print("="*50)
            print("")
            print("AHORA EL SISTEMA:")
            print("✓ Solo transcribe audio a texto")
            print("✓ Sin complicaciones de speakers")
            print("✓ Interfaz simplificada")
            print("✓ Resultado limpio y directo")
            print("")
            print("¡Prueba https://audio.comunsoftia.com/!")
            print("Solo transcripción, simple y efectiva.")
            
        else:
            print(f"Error: {output}")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_no_speakers.py api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()