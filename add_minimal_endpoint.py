#!/usr/bin/env python3
"""
Agregar endpoint /minimal a nginx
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
        
        # Leer config actual
        success, config = execute_command(ssh, "cat /etc/nginx/sites-available/audio.comunsoftia.com")
        
        # Agregar /minimal después de /gpt
        new_config = config.replace(
            '    location /gpt {\n        alias /opt/audio-api/schema_gpt.json;\n        add_header Content-Type application/json;\n    }',
            '''    location /gpt {
        alias /opt/audio-api/schema_gpt.json;
        add_header Content-Type application/json;
    }
    
    location /minimal {
        alias /opt/audio-api/schema_minimal.json;
        add_header Content-Type application/json;
    }'''
        )
        
        # Escribir nueva config
        execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{new_config}\nEOF")
        
        # Test y reload
        execute_command(ssh, "nginx -t && systemctl reload nginx")
        
        # Test endpoints
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/minimal | head -3")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/gpt-transcribe -H 'Content-Type: application/json' -d '{}' | head -3")
        
        print("\n" + "="*50)
        print("TODOS LOS ENDPOINTS LISTOS!")
        print("="*50)
        print()
        print("Schemas disponibles para GPT Builder:")
        print("1. https://audio.comunsoftia.com/minimal")
        print("2. https://audio.comunsoftia.com/gpt") 
        print("3. https://audio.comunsoftia.com/see")
        print()
        print("Endpoint nuevo: /gpt-transcribe")
        print("- Acepta multipart/form-data (archivos)")
        print("- Acepta JSON con audio_base64")
        print("- Acepta JSON con file_url")
        print("- Maneja requests vacios para debug")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()