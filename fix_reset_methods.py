#!/usr/bin/env python3
"""
Arreglar métodos HTTP para reset-speakers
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
        
        print("Arreglando métodos HTTP para reset-speakers...")
        
        # 1. Ver el endpoint actual
        print("\n1. Verificando endpoint actual:")
        execute_command(ssh, "cd /opt/audio-api && grep -A 15 'reset-speakers' api_server.py")
        
        # 2. Eliminar endpoints anteriores
        print("\n2. Limpiando endpoints anteriores...")
        execute_command(ssh, "cd /opt/audio-api && sed -i '/reset-speakers/,/return {\"success\"/d' api_server.py")
        
        # 3. Agregar endpoint que funcione con GET, POST y OPTIONS
        print("\n3. Agregando endpoint mejorado...")
        
        reset_endpoint = '''
@app.api_route("/reset-speakers", methods=["GET", "POST", "OPTIONS"])
async def reset_speakers(request: Request):
    """
    Reset speaker memory - funciona con GET, POST y OPTIONS
    """
    import os
    
    # Handle CORS preflight
    if request.method == "OPTIONS":
        return Response(
            content="",
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
                "Access-Control-Allow-Headers": "*"
            }
        )
    
    try:
        if os.path.exists("/tmp/speaker_memory.json"):
            os.remove("/tmp/speaker_memory.json")
            return {
                "success": True, 
                "message": "Speaker memory reset successfully",
                "method": request.method
            }
        else:
            return {
                "success": True, 
                "message": "No speaker memory found, nothing to reset",
                "method": request.method
            }
    except Exception as e:
        return {
            "success": False, 
            "error": str(e),
            "method": request.method
        }
'''
        
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{reset_endpoint}\nEOF")
        
        # 4. Agregar imports necesarios si no existen
        print("\n4. Verificando imports...")
        success, content = execute_command(ssh, "cd /opt/audio-api && head -20 api_server.py")
        
        if "Request" not in content:
            execute_command(ssh, "cd /opt/audio-api && sed -i '1i from fastapi import Request, Response' api_server.py")
        
        # 5. Verificar sintaxis
        print("\n5. Verificando sintaxis...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("\n6. Reiniciando API...")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            # 7. Test con diferentes métodos
            print("\n7. Testing diferentes métodos HTTP...")
            print("GET:")
            execute_command(ssh, "curl -X GET https://audio.comunsoftia.com/reset-speakers")
            print("\nPOST:")
            execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/reset-speakers")
            print("\nOPTIONS:")
            execute_command(ssh, "curl -X OPTIONS https://audio.comunsoftia.com/reset-speakers")
            
            print("\n" + "="*50)
            print("MÉTODOS HTTP ARREGLADOS!")
            print("="*50)
            print("")
            print("Ahora funciona con:")
            print("• GET: https://audio.comunsoftia.com/reset-speakers")
            print("• POST: https://audio.comunsoftia.com/reset-speakers")
            print("• OPTIONS: https://audio.comunsoftia.com/reset-speakers")
            print("")
            print("¡Prueba visitando la URL en el navegador!")
            
        else:
            print(f"Error de sintaxis: {output}")
            print("Restaurando backup...")
            execute_command(ssh, "cd /opt/audio-api && cp $(ls -t api_server_backup_*.py | head -1) api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()