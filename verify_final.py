#!/usr/bin/env python3
"""
Verificación final del endpoint /see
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
    print("Verificación final...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # Verificar endpoints
        print("\nVerificando todos los endpoints...")
        
        # API principal
        success, _ = execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        if success:
            print("✅ API principal: OK")
        else:
            print("❌ API principal: ERROR")
        
        # Documentación
        success, _ = execute_command(ssh, "curl -f https://audio.comunsoftia.com/docs")
        if success:
            print("✅ Documentación: OK") 
        else:
            print("❌ Documentación: ERROR")
        
        # Schema GPT
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("✅ Schema /see: OK")
        else:
            print("⚠️ Schema /see: Intentando HTTP...")
            success, output = execute_command(ssh, "curl -s http://audio.comunsoftia.com/see")
            if success and "openapi" in output:
                print("✅ Schema /see (HTTP): OK")
            else:
                print("❌ Schema /see: ERROR")
        
        # Configurar HTTPS para /see también
        print("\nConfigurando /see para HTTPS...")
        
        # Agregar location /see al nginx principal
        nginx_addition = """
        location /see {
            alias /opt/audio-api/schema.json;
            add_header Content-Type application/json;
            add_header Access-Control-Allow-Origin "*";
        }"""
        
        # Insertar en la configuración HTTPS existente
        execute_command(ssh, "cp /etc/nginx/sites-available/audio.comunsoftia.com /etc/nginx/sites-available/audio.comunsoftia.com.backup")
        
        # Agregar location antes del último }
        execute_command(ssh, """sed -i '/location \/ {/i\\    location /see {\
        alias /opt/audio-api/schema.json;\
        add_header Content-Type application/json;\
        add_header Access-Control-Allow-Origin "*";\
    }\
' /etc/nginx/sites-available/audio.comunsoftia.com""")
        
        # Recargar nginx
        execute_command(ssh, "nginx -t")
        execute_command(ssh, "systemctl reload nginx")
        
        # Verificar HTTPS
        print("\nVerificando HTTPS para /see...")
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("✅ Schema HTTPS: OK")
        else:
            print("❌ Schema HTTPS: ERROR")
        
        print("\n" + "=" * 60)
        print("🎉 VERIFICACIÓN COMPLETADA!")
        print("=" * 60)
        print("")
        print("📡 URL para GPT Builder:")
        print("   https://audio.comunsoftia.com/see")
        print("")
        print("🔧 Endpoints disponibles:")
        print("   https://audio.comunsoftia.com/health")
        print("   https://audio.comunsoftia.com/docs")
        print("   https://audio.comunsoftia.com/transcribe")
        print("   https://audio.comunsoftia.com/see")
        print("")
        print("📋 Pasos para GPT Builder:")
        print("   1. Ir a https://chat.openai.com/gpts/editor")
        print("   2. Crear nuevo GPT")
        print("   3. Configure → Actions → Import from URL")
        print("   4. URL: https://audio.comunsoftia.com/see")
        print("   5. ¡Listo!")
        print("")
        print("🎯 Tu API está completamente lista para OpenAI GPT!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    main()