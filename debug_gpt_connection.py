#!/usr/bin/env python3
"""
Debug de la conexión GPT -> API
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
    print("Diagnosticando problema GPT -> API...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Verificar logs de la API
        print("\n1. Verificando logs de la API...")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 50")
        
        # 2. Verificar logs de nginx
        print("\n2. Verificando logs de nginx...")
        execute_command(ssh, "tail -n 20 /var/log/nginx/access.log")
        execute_command(ssh, "tail -n 20 /var/log/nginx/error.log")
        
        # 3. Test manual del endpoint transcribe
        print("\n3. Test manual del endpoint /transcribe...")
        
        # Crear archivo de audio de prueba
        execute_command(ssh, "cd /opt/audio-api && echo 'testing' | espeak --stdout > test.wav 2>/dev/null || echo 'espeak no disponible'")
        
        # Test con curl
        test_cmd = """curl -X POST "https://audio.comunsoftia.com/transcribe" \
-H "accept: application/json" \
-H "Content-Type: multipart/form-data" \
-F "audio_file=@/dev/null" \
-F "language=es" \
-w "HTTP_CODE:%{http_code}" -s"""
        
        execute_command(ssh, test_cmd)
        
        # 4. Verificar que la API reciba requests
        print("\n4. Monitoreando requests en tiempo real...")
        print("Ejecuta una prueba en GPT ahora mismo...")
        
        # Monitorear logs en tiempo real por 30 segundos
        execute_command(ssh, "timeout 30 tail -f /var/log/nginx/access.log | grep transcribe || echo 'No requests received'")
        
        # 5. Verificar configuración CORS
        print("\n5. Verificando CORS...")
        execute_command(ssh, "curl -H 'Origin: https://chat.openai.com' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: Content-Type' -X OPTIONS https://audio.comunsoftia.com/transcribe -v")
        
        # 6. Verificar el endpoint desde diferentes IPs
        print("\n6. Verificando accesibilidad...")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe")
        
        # 7. Verificar tamaño máximo de archivo
        print("\n7. Verificando configuración de tamaño de archivo...")
        execute_command(ssh, "grep -r client_max_body_size /etc/nginx/")
        
        print("\n" + "=" * 60)
        print("POSIBLES PROBLEMAS Y SOLUCIONES:")
        print("=" * 60)
        print("1. CORS: OpenAI necesita headers CORS específicos")
        print("2. Timeout: La API puede estar tardando mucho")
        print("3. Tamaño archivo: Límite muy bajo para audios")
        print("4. SSL: Problemas con certificados")
        print("5. Rate limiting: Demasiadas restricciones")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    main()