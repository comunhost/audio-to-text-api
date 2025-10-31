#!/usr/bin/env python3
"""
Monitor simple para requests de GPT
"""

import paramiko
import time

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'

def main():
    print("MONITOREO EN TIEMPO REAL - API AUDIO A TEXTO")
    print("============================================================")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("Conectando al VPS...")
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        print("Conectado!")
        
        # Verificar estado
        print("\nVerificando estado actual...")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s https://audio.comunsoftia.com/health")
        stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8')
        if "healthy" in output:
            print("API: OK")
        else:
            print("API: ERROR")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s https://audio.comunsoftia.com/see | head -c 50")
        stdout.channel.recv_exit_status()
        output = stdout.read().decode('utf-8')
        if "openapi" in output:
            print("Schema: OK")
        else:
            print("Schema: ERROR")
        
        print("\n" + "="*60)
        print("MONITOREANDO REQUESTS DE OPENAI GPT...")
        print("Ve a tu GPT y sube un audio AHORA")
        print("Los requests apareceran aqui:")
        print("="*60)
        
        # Monitorear logs
        stdin, stdout, stderr = ssh.exec_command("tail -f /var/log/nginx/access.log")
        
        try:
            while True:
                line = stdout.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                
                # Filtrar solo requests relevantes
                if any(keyword in line for keyword in ['transcribe', 'see', 'POST', 'chat.openai.com']):
                    timestamp = time.strftime("%H:%M:%S")
                    print(f"[{timestamp}] {line.strip()}")
                    
                    # Analizar el request
                    if 'POST' in line and 'transcribe' in line:
                        if '200' in line:
                            print("    --> REQUEST EXITOSO!")
                        elif '500' in line:
                            print("    --> ERROR 500 en la API")
                        elif '400' in line:
                            print("    --> ERROR 400 - Request invalido")
                        elif '404' in line:
                            print("    --> ERROR 404 - Endpoint no encontrado")
                    
                    if 'GET' in line and 'see' in line:
                        print("    --> GPT cargando schema")
                        
        except KeyboardInterrupt:
            print("\n\nMonitoreo detenido por el usuario")
            
    except Exception as e:
        print(f"Error: {e}")
        
        # Si falla, intentar comando mas simple
        print("\nIntentando comando simple...")
        try:
            stdin, stdout, stderr = ssh.exec_command("tail -5 /var/log/nginx/access.log")
            stdout.channel.recv_exit_status()
            output = stdout.read().decode('utf-8')
            print("Ultimos requests:")
            print(output)
        except:
            print("No se pudieron leer logs")
    
    finally:
        ssh.close()
        print("Conexion cerrada")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nMonitoreo finalizado")

# Instrucciones adicionales
print("\n" + "="*60)
print("INSTRUCCIONES:")
print("1. Ejecuta este script")
print("2. Ve a tu GPT en otra ventana")
print("3. Sube un archivo de audio")
print("4. Observa aqui los requests en tiempo real")
print("5. Presiona Ctrl+C para parar")
print("="*60)