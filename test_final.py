#!/usr/bin/env python3
"""
Test final del endpoint /see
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
    print("Test final del endpoint /see...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("\nVerificando endpoint /see...")
        success, output = execute_command(ssh, "curl -s https://audio.comunsoftia.com/see")
        
        if success and "openapi" in output and "3.1.0" in output:
            print("\nRESULTADO: ENDPOINT /see FUNCIONANDO CORRECTAMENTE!")
            print("\nContenido del schema:")
            print(output[:200] + "...")
            
            print("\n" + "=" * 60)
            print("LISTO PARA GPT BUILDER!")
            print("=" * 60)
            print("\nURL CONFIRMADA: https://audio.comunsoftia.com/see")
            print("\nPasos:")
            print("1. Ir a: https://chat.openai.com/gpts/editor")
            print("2. Crear nuevo GPT")
            print("3. Configure -> Actions -> Import from URL")
            print("4. Pegar: https://audio.comunsoftia.com/see")
            print("5. Confirmar")
            print("\nSi GPT Builder no acepta la URL, entonces el problema")
            print("puede ser de DNS o acceso desde OpenAI.")
            print("En ese caso, usa el archivo local gpt_schema.json")
            
            return True
        else:
            print("ERROR: Endpoint no funciona correctamente")
            print(f"Output: {output}")
            return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nEndpoint verificado y funcionando!")
    else:
        print("\nEndpoint tiene problemas.")