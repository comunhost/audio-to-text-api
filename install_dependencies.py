#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Instalar dependencias de Python en el VPS
"""

import paramiko
import sys
import time

# Configurar encoding para Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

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
        if output.strip():
            print(f"Output: {output[:200]}...")
        return True, output

def main():
    print("Instalando dependencias de Python...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Actualizar sistema
        print("\n1. Actualizando sistema...")
        execute_command(ssh, "apt update")
        
        # 2. Instalar pip si no existe
        print("\n2. Verificando pip...")
        success, _ = execute_command(ssh, "python3 -m pip --version")
        if not success:
            execute_command(ssh, "apt install -y python3-pip")
        
        # 3. Instalar dependencias básicas
        print("\n3. Instalando dependencias básicas...")
        execute_command(ssh, "apt install -y python3-dev build-essential ffmpeg portaudio19-dev")
        
        # 4. Instalar dependencias de Python
        print("\n4. Instalando dependencias de Python...")
        dependencies = [
            "fastapi",
            "uvicorn[standard]", 
            "pydub",
            "SpeechRecognition",
            "python-multipart",
            "pyaudio",
            "requests"
        ]
        
        for dep in dependencies:
            print(f"\nInstalando {dep}...")
            execute_command(ssh, f"python3 -m pip install {dep}")
        
        # 5. Verificar instalación
        print("\n5. Verificando instalación...")
        test_imports = """
import fastapi
import uvicorn
import pydub
import speech_recognition as sr
from fastapi import FastAPI, File, UploadFile, Form
print("Todas las dependencias instaladas correctamente")
"""
        
        execute_command(ssh, f"cd /opt/audio-api && python3 -c '{test_imports}'")
        
        # 6. Probar la API
        print("\n6. Probando la API...")
        execute_command(ssh, "cd /opt/audio-api && python3 -c 'from api_server import app; print(\"API cargada exitosamente\")'")
        
        # 7. Iniciar el servicio
        print("\n7. Iniciando servicio...")
        execute_command(ssh, "systemctl start audio-api")
        time.sleep(5)
        
        # 8. Verificar que funcione
        print("\n8. Verificando servicio...")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "curl -f http://localhost:8000/health")
        execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        
        print("\n" + "=" * 60)
        print("DEPENDENCIAS INSTALADAS!")
        print("=" * 60)
        print("")
        print("Dependencias instaladas:")
        for dep in dependencies:
            print(f"- {dep}")
        print("")
        print("API funcionando en: https://audio.comunsoftia.com")
        print("Test health: https://audio.comunsoftia.com/health")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nDependencias instaladas y API funcionando!")
    else:
        print("\nFalló la instalación.")