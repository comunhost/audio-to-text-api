#!/usr/bin/env python3
"""
Crear interfaz web simple sin caracteres especiales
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
        
        print("Creando interfaz web simple...")
        
        # HTML simple
        simple_html = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Conversor Audio a Texto</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .header { background: #007cba; color: white; padding: 20px; border-radius: 10px; text-align: center; }
        .upload-area { border: 2px dashed #ccc; padding: 40px; text-align: center; margin: 20px 0; border-radius: 10px; }
        .upload-area:hover { border-color: #007cba; background: #f8f9fa; }
        input[type="file"] { margin: 10px 0; padding: 10px; width: 100%; }
        select { padding: 10px; margin: 10px; border-radius: 5px; border: 1px solid #ccc; }
        button { background: #007cba; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        button:hover { background: #005a87; }
        button:disabled { opacity: 0.6; cursor: not-allowed; }
        .result { background: #f8f9fa; padding: 20px; margin: 20px 0; border-radius: 5px; border-left: 5px solid #007cba; display: none; }
        .transcription { background: white; padding: 15px; margin: 10px 0; border-radius: 5px; border: 1px solid #ddd; }
        .metadata { font-size: 14px; color: #666; margin-top: 10px; }
        .loading { animation: spin 1s linear infinite; }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <div class="header">
        <h1>Conversor Audio a Texto</h1>
        <p>Transcripcion profesional para WhatsApp, MP3, WAV y mas</p>
    </div>
    
    <div class="upload-area">
        <h3>Sube tu archivo de audio</h3>
        <p>Soporta: OGG (WhatsApp), MP3, WAV, M4A, AAC, FLAC</p>
        <input type="file" id="audioFile" accept="audio/*">
        <br>
        <label>Idioma:</label>
        <select id="language">
            <option value="es">Espanol</option>
            <option value="en">English</option>
            <option value="fr">Francais</option>
            <option value="de">Deutsch</option>
            <option value="it">Italiano</option>
            <option value="pt">Portugues</option>
        </select>
        <br><br>
        <button id="transcribeBtn" onclick="transcribeAudio()" disabled>Transcribir Audio</button>
    </div>
    
    <div id="result" class="result"></div>

    <script>
        const audioFile = document.getElementById('audioFile');
        const transcribeBtn = document.getElementById('transcribeBtn');
        const result = document.getElementById('result');
        
        audioFile.addEventListener('change', function() {
            transcribeBtn.disabled = !audioFile.files[0];
            if (audioFile.files[0]) {
                transcribeBtn.textContent = 'Transcribir: ' + audioFile.files[0].name;
            }
        });
        
        async function transcribeAudio() {
            const file = audioFile.files[0];
            const language = document.getElementById('language').value;
            
            if (!file) {
                alert('Selecciona un archivo de audio');
                return;
            }
            
            if (file.size > 50 * 1024 * 1024) {
                showResult('error', 'El archivo es muy grande. Maximo 50MB.');
                return;
            }
            
            const formData = new FormData();
            formData.append('audio_file', file);
            formData.append('language', language);
            
            transcribeBtn.disabled = true;
            transcribeBtn.innerHTML = '<span class="loading">⟳</span> Transcribiendo...';
            showResult('', 'Procesando audio, por favor espera...');
            
            try {
                const response = await fetch('https://audio.comunsoftia.com/transcribe', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    showResult('success', 
                        '<h3>Transcripcion completada</h3>' +
                        '<div class="transcription">' + data.transcription + '</div>' +
                        '<div class="metadata">' +
                        '<strong>Archivo:</strong> ' + (data.metadata.filename || file.name) + ' | ' +
                        '<strong>Idioma:</strong> ' + data.metadata.language + ' | ' +
                        '<strong>Caracteres:</strong> ' + data.metadata.character_count +
                        '</div>' +
                        '<button onclick="copyText()">Copiar Texto</button>'
                    );
                    window.lastTranscription = data.transcription;
                } else {
                    showResult('error', 'Error: ' + data.error);
                }
            } catch (error) {
                showResult('error', 'Error de conexion: ' + error.message);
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
        
        function copyText() {
            navigator.clipboard.writeText(window.lastTranscription).then(() => {
                alert('Texto copiado al portapapeles');
            });
        }
    </script>
</body>
</html>"""
        
        # Crear directorio y archivo
        execute_command(ssh, "mkdir -p /var/www/html/audio")
        execute_command(ssh, f"cat > /var/www/html/audio/index.html << 'EOF'\n{simple_html}\nEOF")
        
        # Configurar nginx para servir la web
        nginx_web_config = """server {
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
    location ~ ^/(health|docs|redoc|formats|languages) {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}"""
        
        execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{nginx_web_config}\nEOF")
        
        # Reload nginx
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        
        # Test
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
        
        print("\n" + "="*50)
        print("INTERFAZ WEB CREADA!")
        print("="*50)
        print("")
        print("URL: https://audio.comunsoftia.com")
        print("")
        print("Caracteristicas:")
        print("- Interfaz simple y funcional")
        print("- Soporta todos los formatos de audio")
        print("- Funciona desde cualquier navegador")
        print("- Copia automatica de resultados")
        print("")
        print("SOLUCION COMPLETA:")
        print("1. Los usuarios van a https://audio.comunsoftia.com")
        print("2. Suben sus archivos de audio (WhatsApp, MP3, etc)")
        print("3. Obtienen transcripcion inmediatamente")
        print("4. Pueden copiar el resultado")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()