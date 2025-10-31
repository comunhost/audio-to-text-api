#!/usr/bin/env python3
"""
Monitoreo en tiempo real de requests de GPT
"""

import paramiko
import threading
import time

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'

def execute_command_live(ssh, command):
    """Ejecutar comando y mostrar output en tiempo real"""
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    
    # Leer output en tiempo real
    while True:
        line = stdout.readline()
        if not line:
            break
        print(f"LOG: {line.strip()}")

def monitor_logs(ssh):
    """Monitorear logs de nginx y API"""
    print("\n=== MONITOREANDO LOGS DE NGINX ===")
    try:
        execute_command_live(ssh, "tail -f /var/log/nginx/access.log | grep -E '(transcribe|see|POST|GET)' --line-buffered")
    except Exception as e:
        print(f"Error monitoreando nginx: {e}")

def monitor_api(ssh):
    """Monitorear logs de la API"""
    print("\n=== MONITOREANDO LOGS DE API ===")
    try:
        execute_command_live(ssh, "journalctl -u audio-api -f --no-pager")
    except Exception as e:
        print(f"Error monitoreando API: {e}")

def show_current_status(ssh):
    """Mostrar estado actual"""
    print("\n=== ESTADO ACTUAL ===")
    
    # API status
    stdin, stdout, stderr = ssh.exec_command("curl -s https://audio.comunsoftia.com/health")
    stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    if "healthy" in output:
        print("✓ API funcionando")
    else:
        print("✗ API con problemas")
    
    # Schema status
    stdin, stdout, stderr = ssh.exec_command("curl -s https://audio.comunsoftia.com/see | head -c 50")
    stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    if "openapi" in output:
        print("✓ Schema funcionando")
    else:
        print("✗ Schema con problemas")
    
    print("\n=== LISTO PARA MONITOREAR ===")
    print("Ahora ve a tu GPT y sube un audio...")
    print("Los requests aparecerán aquí en tiempo real.")
    print("\nPara parar el monitoreo: Ctrl+C")

def main():
    print("MONITOREO EN TIEMPO REAL - API AUDIO A TEXTO")
    print("=" * 60)
    
    # Conectar al VPS
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("Conectando al VPS...")
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        print("✓ Conectado!")
        
        # Mostrar estado actual
        show_current_status(ssh)
        
        # Monitorear logs combinados
        print("\n=== INICIO DEL MONITOREO ===")
        
        # Comando combinado para monitorear todo
        monitor_command = """
        echo "=== MONITOREANDO REQUESTS A LA API ==="
        echo "Timestamp: $(date)"
        echo "Esperando requests de OpenAI GPT..."
        echo ""
        
        # Monitorear nginx access log y API logs simultáneamente
        (tail -f /var/log/nginx/access.log | grep -E '(transcribe|see)' --line-buffered | while read line; do echo "[NGINX] $line"; done) &
        (journalctl -u audio-api -f --no-pager | grep -E '(POST|GET|Error|transcrib)' --line-buffered | while read line; do echo "[API] $line"; done) &
        
        wait
        """
        
        # Ejecutar monitoreo
        stdin, stdout, stderr = ssh.exec_command(monitor_command)
        
        print("👀 MONITOREANDO... (Ctrl+C para parar)")
        print("🎯 Ve a tu GPT y sube un audio ahora")
        print("-" * 60)
        
        # Leer output en tiempo real
        try:
            while True:
                line = stdout.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                print(f"{line.strip()}")
                
        except KeyboardInterrupt:
            print("\n\n⏹️ Monitoreo detenido por el usuario")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        ssh.close()
        print("🔌 Conexión cerrada")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Monitoreo finalizado")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")