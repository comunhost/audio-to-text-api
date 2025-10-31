#!/usr/bin/env python3
"""
Verificar logs actuales para ver si GPT está enviando algo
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
    print("Verificando si GPT está enviando requests...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("\n=== LOGS MÁS RECIENTES ===")
        print("API logs:")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 30")
        
        print("\nNginx access logs:")
        execute_command(ssh, "tail -n 20 /var/log/nginx/access.log")
        
        print("\nNginx error logs:")
        execute_command(ssh, "tail -n 10 /var/log/nginx/error.log")
        
        print("\n=== VERIFICAR QUE EL SERVICIO ESTÉ CORRIENDO ===")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "ps aux | grep python")
        
        print("\n=== TEST DIRECTO A ENDPOINTS ===")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/gpt-transcribe")
        execute_command(ssh, "curl -I https://audio.comunsoftia.com/debug-upload")
        
        print("\n=== CREAR ENDPOINT SUPER SIMPLE PARA CAPTURAR TODO ===")
        
        catch_all_endpoint = '''
@app.api_route("/catch-all", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def catch_all(request: Request):
    """
    Endpoint que captura CUALQUIER request de GPT
    """
    import json
    from datetime import datetime
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        headers = dict(request.headers)
        method = request.method
        url = str(request.url)
        query_params = dict(request.query_params)
        
        # Intentar leer body
        body = await request.body()
        
        log_data = {
            "timestamp": timestamp,
            "method": method,
            "url": url,
            "headers": headers,
            "query_params": query_params,
            "body_size": len(body),
            "body_preview": body[:500].decode('utf-8', errors='ignore') if body else None,
            "user_agent": headers.get("user-agent", ""),
            "content_type": headers.get("content-type", "")
        }
        
        print(f"=== CATCH-ALL REQUEST {timestamp} ===")
        print(json.dumps(log_data, indent=2))
        print("=" * 50)
        
        # Intentar parsear contenido
        response_data = {
            "received": True,
            "timestamp": timestamp,
            "method": method,
            "from_gpt": "openai" in headers.get("user-agent", "").lower() or "gpt" in headers.get("user-agent", "").lower(),
            "details": log_data
        }
        
        # Si viene de GPT, hacer análisis especial
        if "openai" in headers.get("user-agent", "").lower():
            response_data["message"] = "¡Request de OpenAI/GPT detectado!"
            response_data["next_steps"] = "Analizar por qué no viene el archivo"
        
        return response_data
        
    except Exception as e:
        error_response = {
            "error": str(e),
            "timestamp": timestamp,
            "received": False
        }
        print(f"Error en catch-all: {e}")
        return error_response
'''
        
        # Agregar endpoint catch-all
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{catch_all_endpoint}\nEOF")
        
        # Reiniciar API
        execute_command(ssh, "systemctl restart audio-api")
        
        import time
        time.sleep(5)
        
        # Test catch-all
        print("\n=== TEST CATCH-ALL ===")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/catch-all -H 'Content-Type: application/json' -d '{\"test\": \"from curl\"}'")
        
        print("\n" + "="*60)
        print("DIAGNÓSTICO COMPLETO")
        print("="*60)
        print()
        print("Endpoint /catch-all creado para capturar CUALQUIER request")
        print()
        print("PASOS SIGUIENTES:")
        print("1. Ve a tu GPT en ChatGPT")
        print("2. Intenta subir un archivo")
        print("3. Después ejecuta este script otra vez")
        print("4. Veremos si llega ALGÚN request de GPT")
        print()
        print("Si NO aparece nada en los logs:")
        print("→ GPT Builder no está enviando requests")
        print("→ Problema en la configuración del schema")
        print("→ GPT no puede conectar con tu dominio")
        print()
        print("Si SÍ aparece algo:")
        print("→ Veremos exactamente qué está enviando GPT")
        print("→ Por qué no llega el archivo")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()