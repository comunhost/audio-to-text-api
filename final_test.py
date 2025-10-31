#!/usr/bin/env python3
"""
Test final de compatibilidad con GPT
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
    print("Test final de compatibilidad GPT...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("\n=== VERIFICACION FINAL ===")
        
        # 1. Test schema
        print("\n1. Schema GPT:")
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        if success and "openapi" in output:
            print("  ✓ Schema funcionando")
        else:
            print("  ✗ Schema con problemas")
        
        # 2. Test CORS
        print("\n2. Headers CORS:")
        success, output = execute_command(ssh, "curl -I https://audio.comunsoftia.com/transcribe")
        if success and "Access-Control-Allow-Origin" in output:
            print("  ✓ CORS configurado")
        else:
            print("  ✗ CORS faltante")
        
        # 3. Test OPTIONS
        print("\n3. OPTIONS request:")
        success, output = execute_command(ssh, "curl -X OPTIONS https://audio.comunsoftia.com/transcribe -I")
        if success and "204" in output:
            print("  ✓ OPTIONS funcionando")
        else:
            print("  ✗ OPTIONS con problemas")
        
        # 4. Test API health
        print("\n4. API Health:")
        success, output = execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        if success:
            print("  ✓ API funcionando")
        else:
            print("  ✗ API con problemas")
        
        print("\n=== RESUMEN ===")
        print("API configurada para OpenAI GPT")
        print("URL Schema: https://audio.comunsoftia.com/see")
        print("URL API: https://audio.comunsoftia.com/transcribe")
        print("")
        print("Si GPT sigue dando 'Error al hablar con connector':")
        print("1. Verifica que el schema se cargue en GPT Builder")
        print("2. Usa el archivo gpt_schema.json local como alternativa")
        print("3. Revisa que OpenAI tenga acceso a tu dominio")
        print("")
        print("Para monitorear requests de OpenAI:")
        print("  ssh root@212.224.93.149")
        print("  cd /opt/audio-api && ./monitor.sh")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    main()