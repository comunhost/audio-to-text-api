# 🤖 API Documentation - Conversor Audio a Texto para GPT

## Resumen Ejecutivo

Esta API REST permite integrar el conversor de audio a texto con GPTs personalizados de OpenAI. Convierte archivos de audio (WhatsApp OGG, MP3, WAV, etc.) a texto transcrito con formateo profesional usando speech recognition.

## 🚀 Inicio Rápido

### 1. Instalación
```bash
# Instalar dependencias
instalar_api.bat

# O manualmente:
pip install -r requirements.txt
```

### 2. Iniciar Servidor
```bash
# Desarrollo
python iniciar_api.py

# Producción
python iniciar_api.py --production --host 0.0.0.0
```

### 3. Verificar Funcionamiento
- **API Base**: http://localhost:8000
- **Documentación**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📡 Endpoints de la API

### `GET /` - Información General
Información básica de la API y endpoints disponibles.

**Respuesta:**
```json
{
  "message": "API Conversor de Audio a Texto",
  "version": "1.0.0",
  "status": "active",
  "endpoints": {
    "transcribe": "POST /transcribe - Transcribir audio a texto",
    "formats": "GET /formats - Formatos soportados",
    "languages": "GET /languages - Idiomas soportados",
    "health": "GET /health - Estado del servicio"
  }
}
```

### `POST /transcribe` - Transcribir Audio

**Parámetros:**
- `audio_file` (File): Archivo de audio a transcribir
- `language` (String, opcional): Código de idioma (default: "es")
- `engine` (String, opcional): Motor de reconocimiento (default: "google")
- `format_output` (Boolean, opcional): Aplicar formateo profesional (default: true)

**Ejemplo con curl:**
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "audio_file=@audio.ogg" \
  -F "language=es" \
  -F "engine=google" \
  -F "format_output=true"
```

**Respuesta exitosa (200):**
```json
{
  "success": true,
  "transcription": "Hola, este es un mensaje de voz de WhatsApp que ha sido transcrito correctamente.",
  "metadata": {
    "duration": 5.2,
    "file_size": 15360,
    "language": "es",
    "engine": "google",
    "character_count": 85,
    "processing_time": 2.34,
    "filename": "audio.ogg",
    "formatted": true,
    "channels": 1,
    "sample_rate": 16000,
    "format": "ogg"
  }
}
```

**Respuesta de error (400):**
```json
{
  "success": false,
  "error": "Archivo muy grande. Máximo: 50MB",
  "error_code": "INVALID_FILE"
}
```

### `GET /formats` - Formatos Soportados

**Respuesta:**
```json
{
  "supported_formats": ["ogg", "mp3", "wav", "m4a", "aac", "flac"],
  "whatsapp_optimized": true,
  "max_file_size_mb": 50,
  "description": "Formatos de audio compatibles con el convertidor"
}
```

### `GET /languages` - Idiomas Soportados

**Respuesta:**
```json
{
  "languages": [
    {"code": "es", "name": "Español"},
    {"code": "en", "name": "English"},
    {"code": "fr", "name": "Français"},
    {"code": "de", "name": "Deutsch"},
    {"code": "it", "name": "Italiano"},
    {"code": "pt", "name": "Português"}
  ],
  "default": "es",
  "description": "Idiomas disponibles para transcripción"
}
```

### `GET /health` - Estado del Servicio

**Respuesta:**
```json
{
  "status": "healthy",
  "timestamp": 1698765432.123,
  "converter_ready": true
}
```

## 🔧 Códigos de Error

| Código | Descripción | Solución |
|--------|-------------|----------|
| `INVALID_FILE` | Archivo inválido o muy grande | Verificar formato y tamaño |
| `INVALID_LANGUAGE` | Idioma no soportado | Usar códigos válidos (es, en, fr, etc.) |
| `INVALID_ENGINE` | Motor no soportado | Usar "google" o "sphinx" |
| `TRANSCRIPTION_FAILED` | Error en transcripción | Verificar calidad del audio |
| `INTERNAL_ERROR` | Error interno | Contactar soporte técnico |

## 🎯 Configuración para GPT

### Schema OpenAI
El archivo `gpt_schema.json` contiene la definición completa para GPT Builder.

### Instrucciones para GPT
```
Eres un asistente especializado en convertir audios a texto. 

CAPACIDADES:
- Transcribir audios de WhatsApp (.ogg) y otros formatos
- Procesar MP3, WAV, M4A, AAC, FLAC
- Aplicar formateo profesional automático
- Soporte para múltiples idiomas (español, inglés, francés, etc.)
- Optimización específica para cada tipo de audio

COMPORTAMIENTO:
1. Siempre pregunta por el idioma si no está claro
2. Sugiere el mejor motor según el tipo de audio
3. Explica la calidad esperada según el formato
4. Proporciona estadísticas de la transcripción

FORMATOS PREFERIDOS:
- WhatsApp: Optimizado para .ogg
- Podcasts: Usar motor "google" con "es" o "en"
- Conferencias: Solicitar formato WAV si es posible

Cuando recibas un audio, utiliza la API para transcribirlo y presenta el resultado de forma clara y profesional.
```

### URL de la API para GPT
```
http://localhost:8000
```

**⚠️ Importante:** Para uso con GPT, necesitas hacer la API accesible públicamente usando:
- **Ngrok** (recomendado para desarrollo)
- **Servidor VPS** (recomendado para producción)
- **Railway/Heroku** (hosting gratuito)

## 🌐 Despliegue Público

### Opción 1: Ngrok (Desarrollo)
```bash
# Instalar ngrok
# Iniciar API local
python iniciar_api.py

# En otra terminal
ngrok http 8000
```

### Opción 2: Railway (Gratuito)
1. Crear cuenta en Railway.app
2. Conectar repositorio Git
3. Configurar variables de entorno
4. Desplegar automáticamente

### Opción 3: VPS (Producción)
```bash
# En servidor Ubuntu/Debian
python iniciar_api.py --production --host 0.0.0.0 --port 80
```

## 📊 Monitoreo y Logs

### Métricas Disponibles
- Tiempo de procesamiento
- Tamaño de archivos procesados
- Idiomas más utilizados
- Motores de reconocimiento usados
- Errores y su frecuencia

### Logs del Sistema
```bash
# Ver logs en tiempo real
python iniciar_api.py --debug

# Logs se muestran en consola con timestamps
```

## 🔒 Seguridad

### Limitaciones Implementadas
- **Tamaño máximo**: 50MB por archivo
- **Formatos permitidos**: Solo audio válido
- **Rate limiting**: Configurable por IP
- **CORS**: Configurado para desarrollo

### Recomendaciones de Producción
```python
# En api_server.py configurar:
- Rate limiting por IP
- Autenticación API key
- HTTPS obligatorio
- Logs de auditoría
```

## 🧪 Testing

### Test Manual
```bash
# Subir archivo de prueba
curl -X POST "http://localhost:8000/transcribe" \
  -F "audio_file=@test_audio.ogg" \
  -F "language=es"
```

### Test de Carga
```python
# Usar pytest o similar para tests automatizados
pytest test_api.py
```

## 📞 Soporte

### Problemas Comunes

1. **"FFmpeg not found"**
   - Instalar FFmpeg y agregarlo al PATH
   - O colocar ffmpeg.exe en directorio del proyecto

2. **"Connection refused"**
   - Verificar que el servidor esté ejecutándose
   - Comprobar puerto y firewall

3. **"Transcription failed"**
   - Verificar calidad del audio
   - Probar con motor "sphinx" como alternativa

4. **"File too large"**
   - Reducir tamaño del archivo
   - Comprimir audio antes de enviar

### Contacto
- **Issues**: Reportar en repositorio Git
- **Email**: Configurar según necesidades
- **Documentación**: http://localhost:8000/docs

---

**🎉 ¡Tu API está lista para integrarse con GPT de OpenAI!**