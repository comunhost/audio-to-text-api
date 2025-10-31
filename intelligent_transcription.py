#!/usr/bin/env python3
"""
Transcripción inteligente sin etiquetas de personas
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
        
        print("Implementando transcripción inteligente sin etiquetas...")
        
        # 1. Backup
        execute_command(ssh, "cd /opt/audio-api && cp api_server.py api_server_backup_intelligent.py")
        
        # 2. Modificar el formato de conversación para ser inteligente
        print("\n1. Implementando formato inteligente...")
        
        # Reemplazar la lógica de formato de conversación
        intelligent_format = '''
            # Formato inteligente para múltiples archivos
            full_conversation = ""
            if conversation_mode and conversation_parts:
                # Análisis inteligente del contenido
                formatted_parts = []
                
                for i, part in enumerate(conversation_parts):
                    text = part["text"].strip()
                    
                    # Detectar cambios de contexto/speaker por contenido
                    is_new_speaker = detect_context_change(text, formatted_parts)
                    
                    # Formato inteligente basado en contenido
                    if is_new_speaker and formatted_parts:
                        # Agregar separación natural
                        if not text.startswith(("Y", "Entonces", "Además", "También", "Pero")):
                            formatted_parts.append("\\n")
                    
                    # Limpiar y formatear el texto
                    clean_text = clean_and_format_text(text)
                    formatted_parts.append(clean_text)
                
                # Unir todo con formato inteligente
                full_conversation = smart_join_conversation(formatted_parts)
'''
        
        # 3. Agregar funciones inteligentes
        intelligent_functions = '''
def detect_context_change(current_text, previous_parts):
    """
    Detectar cambio de contexto/speaker por contenido sin etiquetas
    """
    if not previous_parts:
        return False
    
    # Obtener último texto significativo
    last_text = ""
    for part in reversed(previous_parts):
        if isinstance(part, str) and len(part.strip()) > 10:
            last_text = part.strip()
            break
    
    if not last_text:
        return False
    
    current_lower = current_text.lower()
    last_lower = last_text.lower()
    
    # Indicadores de cambio de speaker
    change_indicators = [
        # Respuestas directas
        current_text.startswith(("Sí", "No", "Claro", "Exacto", "Correcto", "Perfecto")),
        # Saludos/despedidas
        any(word in current_lower[:20] for word in ["hola", "buenas", "gracias", "perfecto"]),
        # Cambio de tema
        any(word in current_lower[:30] for word in ["bueno", "entonces", "ahora", "respecto"]),
        # Preguntas vs afirmaciones
        (current_text.count("?") > 0) != (last_text.count("?") > 0),
        # Diferencia significativa en longitud
        abs(len(current_text) - len(last_text)) > 200
    ]
    
    return any(change_indicators)

def clean_and_format_text(text):
    """
    Limpiar y formatear texto de manera inteligente
    """
    # Limpiar texto
    text = text.strip()
    
    # Asegurar puntuación correcta
    if text and text[-1] not in ".!?":
        text += "."
    
    # Capitalizar primera letra
    if text:
        text = text[0].upper() + text[1:]
    
    return text

def smart_join_conversation(parts):
    """
    Unir conversación de manera inteligente con puntuación natural
    """
    result = ""
    
    for i, part in enumerate(parts):
        if part == "\\n":
            result += "\\n\\n"
        else:
            # Agregar el texto
            if result and not result.endswith(("\\n", " ")):
                # Determinar separador inteligente
                if should_use_comma(result, part):
                    result += ", "
                elif should_use_period(result):
                    result += ". "
                else:
                    result += " "
            
            result += part
    
    return result.strip()

def should_use_comma(previous_text, current_text):
    """
    Determinar si usar coma entre frases
    """
    if not previous_text or not current_text:
        return False
    
    # Usar coma si el texto actual continúa la idea
    continuation_words = ["y", "entonces", "además", "también", "pero", "sin embargo"]
    return any(current_text.lower().startswith(word) for word in continuation_words)

def should_use_period(text):
    """
    Determinar si usar punto
    """
    return text and text[-1] not in ".!?\\n"
'''
        
        # 4. Insertar las funciones en el archivo
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{intelligent_functions}\nEOF")
        
        # 5. Reemplazar la sección de formato de conversación
        execute_command(ssh, """cd /opt/audio-api && sed -i '/# Formatear conversación completa/,/full_conversation = format_conversation(conversation_parts)/c\\
        # Formatear conversación de manera inteligente\\
        full_conversation = ""\\
        if conversation_mode and conversation_parts:\\
            formatted_parts = []\\
            \\
            for i, part in enumerate(conversation_parts):\\
                text = part["text"].strip()\\
                \\
                # Detectar cambios de contexto\\
                is_new_speaker = detect_context_change(text, formatted_parts)\\
                \\
                if is_new_speaker and formatted_parts:\\
                    if not text.lower().startswith(("y", "entonces", "además", "también", "pero")):\\
                        formatted_parts.append("\\\\n")\\
                \\
                clean_text = clean_and_format_text(text)\\
                formatted_parts.append(clean_text)\\
            \\
            full_conversation = smart_join_conversation(formatted_parts)' api_server.py""")
        
        # 6. Habilitar conversation_mode por defecto para múltiples archivos
        execute_command(ssh, "cd /opt/audio-api && sed -i 's/conversation_mode: bool = Form(False)/conversation_mode: bool = Form(True)/g' api_server.py")
        
        # 7. Verificar sintaxis y reiniciar
        print("\n2. Verificando sintaxis...")
        success, output = execute_command(ssh, "cd /opt/audio-api && python3 -m py_compile api_server.py")
        
        if success:
            print("\n3. Reiniciando API...")
            execute_command(ssh, "systemctl restart audio-api")
            
            import time
            time.sleep(5)
            
            execute_command(ssh, "curl -I https://audio.comunsoftia.com/")
            
            print("\n" + "="*50)
            print("TRANSCRIPCIÓN INTELIGENTE IMPLEMENTADA!")
            print("="*50)
            print("")
            print("CARACTERÍSTICAS INTELIGENTES:")
            print("• Detecta cambios de contexto automáticamente")
            print("• Usa puntuación natural (comas, puntos)")
            print("• Formatea texto de manera fluida")
            print("• Une conversaciones con separación inteligente")
            print("• SIN etiquetas 'Persona 1', 'Persona 2'")
            print("")
            print("RESULTADO:")
            print("- Múltiples archivos → Conversación fluida")
            print("- Puntuación automática inteligente")  
            print("- Separación natural entre speakers")
            print("- Texto limpio y profesional")
            print("")
            print("¡Prueba https://audio.comunsoftia.com/!")
            print("Sube múltiples archivos y verás formato inteligente.")
            
        else:
            print(f"Error de sintaxis: {output}")
            execute_command(ssh, "cd /opt/audio-api && cp api_server_backup_intelligent.py api_server.py")
            execute_command(ssh, "systemctl restart audio-api")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()