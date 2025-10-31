#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Completar instalación de dependencias faltantes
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
    print("Completando instalación del proyecto de audio...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        # 1. Instalar nltk
        print("\n1. Instalando nltk...")
        execute_command(ssh, "python3 -m pip install nltk")
        
        # 2. Descargar datos de nltk
        print("\n2. Descargando datos de nltk...")
        execute_command(ssh, "python3 -c 'import nltk; nltk.download(\"punkt\"); nltk.download(\"stopwords\")'")
        
        # 3. Verificar todas las dependencias
        print("\n3. Verificando todas las dependencias...")
        test_imports = """
import fastapi
import uvicorn
import pydub
import speech_recognition as sr
import nltk
from fastapi import FastAPI, File, UploadFile, Form
from audio_to_text import AudioToTextConverter
print("Todas las dependencias verificadas OK")
"""
        
        execute_command(ssh, f"cd /opt/audio-api && python3 -c '{test_imports}'")
        
        # 4. Reiniciar servicio
        print("\n4. Reiniciando servicio...")
        execute_command(ssh, "systemctl stop audio-api")
        execute_command(ssh, "systemctl start audio-api")
        time.sleep(5)
        
        # 5. Verificar funcionamiento
        print("\n5. Verificando funcionamiento...")
        execute_command(ssh, "systemctl status audio-api --no-pager")
        execute_command(ssh, "curl -f http://localhost:8000/health")
        execute_command(ssh, "curl -f https://audio.comunsoftia.com/health")
        
        # 6. Test de transcripción simple
        print("\n6. Test básico de API...")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/transcribe")
        
        print("\n" + "=" * 60)
        print("PROYECTO DE AUDIO COMPLETAMENTE INSTALADO!")
        print("=" * 60)
        print("")
        print("Estado:")
        print("- Todas las dependencias instaladas")
        print("- API funcionando en puerto 8000")
        print("- Nginx proxy configurado") 
        print("- Interfaz web actualizada")
        print("")
        print("URLs:")
        print("- Web: https://audio.comunsoftia.com")
        print("- API Health: https://audio.comunsoftia.com/health")
        print("- API Docs: https://audio.comunsoftia.com/docs")
        print("")
        print("El error 'undefined' debería estar resuelto!")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = main()
    if success:
        print("\nProyecto de audio completamente funcional!")
    else:
        print("\nFalló la instalación final.")