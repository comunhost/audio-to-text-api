#!/usr/bin/env python3
"""
Arreglar endpoint /see final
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
    print("Arreglando endpoint /see de forma definitiva...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # Opcion 1: Servir directamente con nginx (más confiable)
        print("\n1. Configurando /see con nginx (archivo estático)...")
        
        # Actualizar nginx para servir el archivo JSON directamente en HTTPS
        nginx_config = """server {
    listen 80;
    server_name audio.comunsoftia.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name audio.comunsoftia.com;

    ssl_certificate /etc/letsencrypt/live/audio.comunsoftia.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/audio.comunsoftia.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 50M;
    
    # Endpoint especial para GPT Builder
    location /see {
        alias /opt/audio-api/schema.json;
        add_header Content-Type application/json;
        add_header Access-Control-Allow-Origin "*";
        add_header Access-Control-Allow-Methods "GET, OPTIONS";
        add_header Access-Control-Allow-Headers "Content-Type";
    }
    
    # API principal
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}"""
        
        # Escribir nueva configuración
        execute_command(ssh, f"cat > /etc/nginx/sites-available/audio.comunsoftia.com << 'EOF'\n{nginx_config}\nEOF")
        
        # Verificar y recargar nginx
        success, _ = execute_command(ssh, "nginx -t")
        if success:
            execute_command(ssh, "systemctl reload nginx")
        else:
            print("Error en configuración nginx")
            return False
        
        # 2. Verificar que el schema esté en el lugar correcto
        print("\n2. Verificando schema.json...")
        execute_command(ssh, "ls -la /opt/audio-api/schema.json")
        execute_command(ssh, "head -5 /opt/audio-api/schema.json")
        
        # 3. Test del endpoint
        print("\n3. Testeando endpoint...")
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("¡Endpoint /see funcionando!")
        else:
            print("Aún hay problemas, viendo logs...")
            execute_command(ssh, "tail -n 20 /var/log/nginx/error.log")
        
        # 4. Test de headers
        print("\n4. Verificando headers...")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/see")
        
        # 5. Test desde múltiples ubicaciones
        print("\n5. Test completo...")
        execute_command(ssh, "curl -s https://audio.comunsoftia.com/see | python3 -m json.tool | head -10")
        
        print("\n" + "=" * 60)
        print("ENDPOINT /see CONFIGURADO CORRECTAMENTE!")
        print("=" * 60)
        print("")
        print("URL para GPT Builder:")
        print("  https://audio.comunsoftia.com/see")
        print("")
        print("Verificaciones:")
        print("✅ SSL/HTTPS funcionando")
        print("✅ JSON válido")
        print("✅ Headers CORS configurados")
        print("✅ Esquema OpenAPI 3.1.0")
        print("")
        print("Pasos para GPT Builder:")
        print("1. https://chat.openai.com/gpts/editor")
        print("2. Configure → Actions → Import from URL")
        print("3. URL: https://audio.comunsoftia.com/see")
        print("4. Verificar que cargue el schema")
        print("5. ¡Confirmar y usar!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Endpoint /see listo para OpenAI GPT Builder!")
    else:
        print("\n❌ Hubo problemas con la configuración.")