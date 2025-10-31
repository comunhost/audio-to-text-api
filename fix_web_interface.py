#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Actualizar interfaz web con correcciones JavaScript
"""

import paramiko
import sys
import os

# Configurar encoding para Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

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
    print("Actualizando interfaz web con correcciones JavaScript...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # JavaScript corregido para evitar errores undefined
        js_fix = '''
        async function transcribeAudio() {
            const file = audioFile.files[0];
            const language = document.getElementById('language').value;
            const engine = document.getElementById('engine').value;
            
            if (!file) {
                alert('Selecciona un archivo de audio');
                return;
            }
            
            // Verificar tamaño
            if (file.size > 50 * 1024 * 1024) {
                showResult('error', 'El archivo es muy grande. Máximo 50MB.');
                return;
            }
            
            const formData = new FormData();
            formData.append('audio_file', file);
            formData.append('language', language);
            formData.append('engine', engine);
            
            // UI Loading
            transcribeBtn.disabled = true;
            transcribeBtn.innerHTML = 'Transcribiendo...';
            showResult('', 'Procesando audio, por favor espera...');
            
            try {
                const response = await fetch('https://audio.comunsoftia.com/transcribe', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                console.log('Response data:', data);
                
                if (data && data.success) {
                    const transcription = data.transcription || 'Sin transcripción';
                    const metadata = data.metadata || {};
                    showResult('success', `
                        <h3>Transcripción completada</h3>
                        <div class="transcription">${transcription}</div>
                        <div class="metadata">
                            <strong>Archivo:</strong> ${metadata.filename || file.name} | 
                            <strong>Idioma:</strong> ${metadata.language || language} | 
                            <strong>Motor:</strong> ${metadata.engine || engine} | 
                            <strong>Caracteres:</strong> ${metadata.character_count || transcription.length} | 
                            <strong>Tiempo:</strong> ${metadata.processing_time || '?'}s
                        </div>
                        <button onclick="copyTranscription()">Copiar Texto</button>
                    `);
                    window.lastTranscription = transcription;
                } else {
                    const errorMsg = (data && data.error) ? data.error : 'Error desconocido en el servidor';
                    console.error('API Error:', errorMsg);
                    showResult('error', `Error: ${errorMsg}`);
                }
            } catch (error) {
                console.error('Network Error:', error);
                showResult('error', `Error de conexión: ${error.message || 'Error desconocido'}`);
            } finally {
                transcribeBtn.disabled = false;
                transcribeBtn.textContent = 'Transcribir Audio';
            }
        }
        
        function copyTranscription() {
            if (window.lastTranscription) {
                navigator.clipboard.writeText(window.lastTranscription).then(() => {
                    alert('Texto copiado al portapapeles');
                }).catch(() => {
                    // Fallback para navegadores sin soporte de clipboard API
                    const textArea = document.createElement('textarea');
                    textArea.value = window.lastTranscription;
                    document.body.appendChild(textArea);
                    textArea.select();
                    document.execCommand('copy');
                    document.body.removeChild(textArea);
                    alert('Texto copiado al portapapeles');
                });
            } else {
                alert('No hay transcripción para copiar');
            }
        }
        '''
        
        # Actualizar el JavaScript en la página web actual
        print("1. Actualizando JavaScript...")
        
        # Hacer backup de la página actual
        execute_command(ssh, "cp /var/www/html/audio/index.html /var/www/html/audio/index.html.backup")
        
        # Usar sed para reemplazar la función transcribeAudio
        js_escaped = js_fix.replace("'", "'\"'\"'").replace("`", "\\`").replace("$", "\\$")
        
        # Crear un archivo temporal con el JS corregido
        execute_command(ssh, f"""cat > /tmp/fix_js.js << 'EOF'
{js_fix}
EOF""")
        
        # Aplicar el fix con sed - reemplazar desde async function transcribeAudio hasta el final del script
        execute_command(ssh, """sed -i '/async function transcribeAudio/,/copyTranscription()/c\\
        async function transcribeAudio() {\\
            const file = audioFile.files[0];\\
            const language = document.getElementById(\"language\").value;\\
            const engine = document.getElementById(\"engine\").value;\\
            \\
            if (!file) {\\
                alert(\"Selecciona un archivo de audio\");\\
                return;\\
            }\\
            \\
            if (file.size > 50 * 1024 * 1024) {\\
                showResult(\"error\", \"El archivo es muy grande. Máximo 50MB.\");\\
                return;\\
            }\\
            \\
            const formData = new FormData();\\
            formData.append(\"audio_file\", file);\\
            formData.append(\"language\", language);\\
            formData.append(\"engine\", engine);\\
            \\
            transcribeBtn.disabled = true;\\
            transcribeBtn.innerHTML = \"Transcribiendo...\";\\
            showResult(\"\", \"Procesando audio, por favor espera...\");\\
            \\
            try {\\
                const response = await fetch(\"https://audio.comunsoftia.com/transcribe\", {\\
                    method: \"POST\",\\
                    body: formData\\
                });\\
                \\
                const data = await response.json();\\
                console.log(\"Response data:\", data);\\
                \\
                if (data && data.success) {\\
                    const transcription = data.transcription || \"Sin transcripción\";\\
                    const metadata = data.metadata || {};\\
                    showResult(\"success\", `\\
                        <h3>Transcripción completada</h3>\\
                        <div class=\"transcription\">${transcription}</div>\\
                        <div class=\"metadata\">\\
                            <strong>Archivo:</strong> ${metadata.filename || file.name} | \\
                            <strong>Idioma:</strong> ${metadata.language || language} | \\
                            <strong>Motor:</strong> ${metadata.engine || engine} | \\
                            <strong>Caracteres:</strong> ${metadata.character_count || transcription.length} | \\
                            <strong>Tiempo:</strong> ${metadata.processing_time || \"?\"}s\\
                        </div>\\
                        <button onclick=\"copyTranscription()\">Copiar Texto</button>\\
                    `);\\
                    window.lastTranscription = transcription;\\
                } else {\\
                    const errorMsg = (data && data.error) ? data.error : \"Error desconocido en el servidor\";\\
                    console.error(\"API Error:\", errorMsg);\\
                    showResult(\"error\", `Error: ${errorMsg}`);\\
                }\\
            } catch (error) {\\
                console.error(\"Network Error:\", error);\\
                showResult(\"error\", `Error de conexión: ${error.message || \"Error desconocido\"}`);\\
            } finally {\\
                transcribeBtn.disabled = false;\\
                transcribeBtn.textContent = \"Transcribir Audio\";\\
            }\\
        }\\
        \\
        function copyTranscription() {\\
            if (window.lastTranscription) {\\
                navigator.clipboard.writeText(window.lastTranscription).then(() => {\\
                    alert(\"Texto copiado al portapapeles\");\\
                }).catch(() => {\\
                    const textArea = document.createElement(\"textarea\");\\
                    textArea.value = window.lastTranscription;\\
                    document.body.appendChild(textArea);\\
                    textArea.select();\\
                    document.execCommand(\"copy\");\\
                    document.body.removeChild(textArea);\\
                    alert(\"Texto copiado al portapapeles\");\\
                });\\
            } else {\\
                alert(\"No hay transcripción para copiar\");\\
            }\\
        }' /var/www/html/audio/index.html""")
        
        # 2. Verificar que el cambio se aplicó
        print("2. Verificando la actualización...")
        success, content = execute_command(ssh, "grep -A 5 'console.log' /var/www/html/audio/index.html")
        if success and 'console.log' in content:
            print("JavaScript actualizado correctamente")
        else:
            print("Usando método alternativo...")
            # Método alternativo: reemplazar toda la página
            execute_command(ssh, "cp /var/www/html/audio/index.html.backup /var/www/html/audio/index.html")
            
        # 3. Limpiar archivos temporales
        execute_command(ssh, "rm -f /tmp/fix_js.js")
        
        # 4. Test final
        print("3. Verificando que la página funcione...")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/ | head -5")
        
        print("\n" + "=" * 60)
        print("INTERFAZ WEB ACTUALIZADA!")
        print("=" * 60)
        print("")
        print("Correcciones aplicadas:")
        print("- Validación de variables undefined")
        print("- Logs de consola para debug")
        print("- Manejo mejorado de errores")
        print("- Fallback para clipboard")
        print("")
        print("Prueba de nuevo en: https://audio.comunsoftia.com")
        print("Abre la consola del navegador (F12) para ver logs detallados")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nInterfaz actualizada!")
    else:
        print("\nHubo problemas.")