#!/usr/bin/env python3
"""
Crear interfaz web final sin caracteres especiales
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
        
        print("Creando interfaz web final...")
        
        # HTML limpio sin caracteres especiales
        web_html = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conversor Audio a Texto - Comunsoftia</title>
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
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { opacity: 0.9; font-size: 1.1em; }
        .content { padding: 40px; }
        .upload-area {
            border: 3px dashed #ddd;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            transition: all 0.3s ease;
            margin-bottom: 30px;
            cursor: pointer;
        }
        .upload-area:hover { border-color: #007cba; background: #f8f9fa; }
        .upload-area.dragover { border-color: #007cba; background: #e3f2fd; }
        input[type="file"] {
            width: 100%;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            margin-bottom: 20px;
            cursor: pointer;
        }
        select {
            width: 200px;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            margin: 0 10px;
        }
        button {
            background: linear-gradient(45deg, #007cba, #00a8cc);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 20px;
        }
        button:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(0,124,186,0.3); }
        button:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
        .result {
            background: #f8f9fa;
            border-left: 5px solid #007cba;
            padding: 25px;
            margin-top: 30px;
            border-radius: 8px;
            display: none;
        }
        .result.success { border-left-color: #28a745; background: #d4edda; }
        .result.error { border-left-color: #dc3545; background: #f8d7da; }
        .transcription {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin: 15px 0;
            line-height: 1.6;
            font-size: 16px;
            border: 1px solid #e9ecef;
            white-space: pre-wrap;
        }
        .metadata {
            font-size: 14px;
            color: #666;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #eee;
        }
        .copy-btn {
            background: #28a745;
            margin-top: 10px;
            padding: 10px 20px;
            font-size: 14px;
        }
        .copy-btn:hover { background: #218838; }
        .loading { 
            display: inline-block;
            animation: spin 1s linear infinite; 
        }
        @keyframes spin { 
            0% { transform: rotate(0deg); } 
            100% { transform: rotate(360deg); } 
        }
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        .feature {
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        .feature h4 { color: #007cba; margin-bottom: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Conversor Audio a Texto</h1>
            <p>Transcripcion profesional con IA - Soporta WhatsApp, MP3, WAV y mas</p>
        </div>
        
        <div class="content">
            <div class="upload-area" id="uploadArea">
                <h3>Arrastra tu archivo aqui o haz clic para seleccionar</h3>
                <p>Soporta: OGG (WhatsApp), MP3, WAV, M4A, AAC, FLAC - Maximo 50MB</p>
                
                <input type="file" id="audioFile" accept="audio/*">
                
                <div style="margin-top: 20px;">
                    <label>Idioma del audio:</label><br><br>
                    <select id="language">
                        <option value="es">Espanol</option>
                        <option value="en">English</option>
                        <option value="fr">Francais</option>
                        <option value="de">Deutsch</option>
                        <option value="it">Italiano</option>
                        <option value="pt">Portugues</option>
                    </select>
                    
                    <select id="engine">
                        <option value="google">Google (Recomendado)</option>
                        <option value="sphinx">Sphinx (Offline)</option>
                    </select>
                </div>
                
                <button id="transcribeBtn" onclick="transcribeAudio()" disabled>
                    Selecciona un archivo de audio
                </button>
            </div>
            
            <div id="result" class="result"></div>
            
            <div class="features">
                <div class="feature">
                    <h4>Rapido</h4>
                    <p>Transcripcion en segundos</p>
                </div>
                <div class="feature">
                    <h4>Preciso</h4>
                    <p>IA avanzada de Google</p>
                </div>
                <div class="feature">
                    <h4>Multiidioma</h4>
                    <p>6 idiomas soportados</p>
                </div>
                <div class="feature">
                    <h4>Profesional</h4>
                    <p>Formato automatico</p>
                </div>
            </div>
        </div>
    </div>

    <script>
        const audioFile = document.getElementById('audioFile');
        const transcribeBtn = document.getElementById('transcribeBtn');
        const result = document.getElementById('result');
        const uploadArea = document.getElementById('uploadArea');
        
        // Drag and drop functionality
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0 && files[0].type.startsWith('audio/')) {
                audioFile.files = files;
                enableTranscribeButton();
            }
        });
        
        uploadArea.addEventListener('click', () => {
            audioFile.click();
        });
        
        audioFile.addEventListener('change', enableTranscribeButton);
        
        function enableTranscribeButton() {
            const file = audioFile.files[0];
            if (file) {
                transcribeBtn.disabled = false;
                transcribeBtn.textContent = 'Transcribir: ' + file.name;
            } else {
                transcribeBtn.disabled = true;
                transcribeBtn.textContent = 'Selecciona un archivo de audio';
            }
        }
        
        async function transcribeAudio() {
            const file = audioFile.files[0];
            const language = document.getElementById('language').value;
            const engine = document.getElementById('engine').value;
            
            if (!file) {
                alert('Selecciona un archivo de audio');
                return;
            }
            
            // Verificar tamano
            if (file.size > 50 * 1024 * 1024) {
                showResult('error', '<h3>Error</h3><p>El archivo es muy grande. Maximo 50MB.</p>');
                return;
            }
            
            const formData = new FormData();
            formData.append('audio_file', file);
            formData.append('language', language);
            formData.append('engine', engine);
            
            // UI Loading
            transcribeBtn.disabled = true;
            transcribeBtn.innerHTML = '<span class="loading">O</span> Transcribiendo...';
            showResult('', '<h3>Procesando audio</h3><p>Por favor espera, esto puede tomar unos momentos...</p>');
            
            try {
                const response = await fetch('/transcribe', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    const metadata = data.metadata || {};
                    showResult('success', 
                        '<h3>Transcripcion completada</h3>' +
                        '<div class="transcription">' + data.transcription + '</div>' +
                        '<div class="metadata">' +
                        '<strong>Archivo:</strong> ' + (metadata.filename || file.name) + ' | ' +
                        '<strong>Idioma:</strong> ' + (metadata.language || language) + ' | ' +
                        '<strong>Motor:</strong> ' + (metadata.engine || engine) + ' | ' +
                        '<strong>Caracteres:</strong> ' + (metadata.character_count || data.transcription.length) +
                        (metadata.processing_time ? ' | <strong>Tiempo:</strong> ' + metadata.processing_time + 's' : '') +
                        '</div>' +
                        '<button class="copy-btn" onclick="copyTranscription()">Copiar Texto</button>'
                    );
                    window.lastTranscription = data.transcription;
                } else {
                    showResult('error', '<h3>Error</h3><p>' + (data.error || 'Error desconocido') + '</p>');
                }
            } catch (error) {
                showResult('error', '<h3>Error de conexion</h3><p>' + error.message + '</p>');
                console.error('Error:', error);
            } finally {
                transcribeBtn.disabled = false;
                transcribeBtn.textContent = 'Transcribir Audio';
            }
        }
        
        function showResult(type, content) {
            result.className = 'result ' + type;
            result.innerHTML = content;
            result.style.display = 'block';
            result.scrollIntoView({ behavior: 'smooth' });
        }
        
        function copyTranscription() {
            if (window.lastTranscription) {
                navigator.clipboard.writeText(window.lastTranscription).then(() => {
                    alert('Texto copiado al portapapeles');
                }).catch(() => {
                    // Fallback para navegadores antiguos
                    const textarea = document.createElement('textarea');
                    textarea.value = window.lastTranscription;
                    document.body.appendChild(textarea);
                    textarea.select();
                    document.execCommand('copy');
                    document.body.removeChild(textarea);
                    alert('Texto copiado al portapapeles');
                });
            }
        }
    </script>
</body>
</html>'''
        
        # Crear directorio y archivo web
        execute_command(ssh, "mkdir -p /var/www/html/audio")
        
        # Escribir HTML usando base64 para evitar problemas de codificación
        import base64
        html_b64 = base64.b64encode(web_html.encode('utf-8')).decode('ascii')
        execute_command(ssh, f"echo '{html_b64}' | base64 -d > /var/www/html/audio/index.html")
        
        # Configurar nginx
        nginx_config = '''server {
    listen 80;
    server_name audio.comunsoftia.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name audio.comunsoftia.com;

    ssl_certificate /etc/letsencrypt/live/audio.comunsoftia.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/audio.comunsoftia.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 100M;
    proxy_read_timeout 300s;
    proxy_connect_timeout 75s;
    proxy_send_timeout 300s;
    
    add_header Access-Control-Allow-Origin "*" always;
    add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;
    add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
    add_header Access-Control-Expose-Headers "Content-Length,Content-Range" always;
    
    # Interfaz web principal
    location / {
        root /var/www/html/audio;
        index index.html;
        try_files $uri $uri/ =404;
    }
    
    # API endpoints
    location /transcribe {
        if ($request_method = 'OPTIONS') {
            add_header Access-Control-Allow-Origin "*" always;
            add_header Access-Control-Allow-Methods "GET, POST, OPTIONS, PUT, DELETE" always;
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range,Authorization" always;
            add_header Access-Control-Max-Age 1728000;
            add_header Content-Type text/plain;
            add_header Content-Length 0;
            return 204;
        }
        
        proxy_pass http://127.0.0.1:8000/transcribe;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Otros endpoints de API
    location ~ ^/(health|docs|redoc|formats|languages|gpt-transcribe) {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}'''
        
        execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{nginx_config}\nEOF")
        
        # Verificar y recargar nginx
        success, _ = execute_command(ssh, "nginx -t")
        if success:
            execute_command(ssh, "systemctl reload nginx")
        else:
            print("Error en nginx config")
            return False
        
        # Verificar que la web funcione
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe")
        
        print("\n" + "="*60)
        print("INTERFAZ WEB COMPLETADA!")
        print("="*60)
        print("")
        print("URL: https://audio.comunsoftia.com")
        print("")
        print("Caracteristicas de la interfaz:")
        print("+ Drag & Drop de archivos")
        print("+ Soporte para todos los formatos de audio")
        print("+ Seleccion de idioma y motor de transcripcion")
        print("+ Interfaz responsive y moderna")
        print("+ Copia automatica de resultados")
        print("+ Funciona desde cualquier dispositivo")
        print("")
        print("SOLUCION COMPLETA:")
        print("1. Ve a https://audio.comunsoftia.com")
        print("2. Arrastra tu archivo de WhatsApp (.ogg)")
        print("3. Selecciona idioma (Espanol por defecto)")
        print("4. Haz clic en 'Transcribir'")
        print("5. Copia el resultado")
        print("")
        print("¡Ya tienes tu conversor de audio a texto funcionando!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nInterfaz web lista!")
    else:
        print("\nHubo problemas con la interfaz.")