# 🎤 Conversor Profesional de Audio a Texto

Convierte archivos de audio de WhatsApp (y otros formatos) a texto con formateo profesional usando OpenAI Whisper.

## ✨ Características

- 🎵 Soporta múltiples formatos: `.ogg`, `.mp3`, `.wav`, `.m4a`, etc.
- 🤖 Usa OpenAI Whisper para transcripción de alta calidad
- ✍️ Formateo profesional automático con puntuación y mayúsculas
- 🌐 Soporte para múltiples idiomas
- 📱 Optimizado para audios de WhatsApp
- 💾 Guarda la transcripción en archivo de texto

## 🚀 Instalación

1. **Instalar dependencias:**
   ```bash
   # Ejecutar el instalador automático (Windows)
   instalar_dependencias.bat
   
   # O manualmente:
   pip install -r requirements.txt
   ```

2. **Instalar FFmpeg:**
   - Windows: Descargar de [ffmpeg.org](https://ffmpeg.org/download.html)
   - Linux: `sudo apt install ffmpeg`
   - macOS: `brew install ffmpeg`

## 📖 Uso

### Uso básico
```bash
python audio_to_text.py audio.ogg
```

### Opciones avanzadas
```bash
# Especificar archivo de salida
python audio_to_text.py audio.mp3 --output mi_transcripcion.txt

# Cambiar idioma (inglés)
python audio_to_text.py audio.wav --language en

# Usar modelo más preciso
python audio_to_text.py audio.ogg --model medium
```

### Parámetros disponibles

- `--output` / `-o`: Archivo de salida (por defecto: `nombre_audio_transcripcion.txt`)
- `--language` / `-l`: Idioma del audio (por defecto: `es` para español)
- `--model` / `-m`: Modelo Whisper (`tiny`, `base`, `small`, `medium`, `large`)

## 🎯 Ejemplos de uso

### Audio de WhatsApp
```bash
python audio_to_text.py "PTT-20231023-WA0001.ogg"
```

### Audio en inglés
```bash
python audio_to_text.py recording.mp3 --language en --model small
```

### Transcripción personalizada
```bash
python audio_to_text.py audio.wav -o transcripcion_final.txt -l es -m medium
```

## 📋 Formatos soportados

- **WhatsApp**: `.ogg`
- **Audio común**: `.mp3`, `.wav`, `.m4a`, `.aac`
- **Otros**: Cualquier formato soportado por FFmpeg

## 🧠 Modelos Whisper

| Modelo | Tamaño | Velocidad | Precisión | Uso recomendado |
|--------|--------|-----------|-----------|------------------|
| `tiny` | 39 MB | Muy rápido | Básica | Pruebas rápidas |
| `base` | 74 MB | Rápido | Buena | **Uso general** |
| `small` | 244 MB | Medio | Muy buena | Audio de calidad |
| `medium` | 769 MB | Lento | Excelente | Audio profesional |
| `large` | 1550 MB | Muy lento | Máxima | Audio complejo |

## 🎨 Formateo automático

El script aplica formateo profesional:

- ✅ Mayúsculas al inicio de oraciones
- ✅ Puntuación correcta
- ✅ Espaciado apropiado
- ✅ División en oraciones coherentes
- ✅ Limpieza de espacios múltiples

## 🔧 Solución de problemas

### Error: "FFmpeg not found"
- Instalar FFmpeg y agregarlo al PATH del sistema

### Error: "CUDA out of memory"
- Usar modelo más pequeño: `--model tiny` o `--model base`

### Audio muy largo
- Usar modelo `small` para balance velocidad/calidad
- El script maneja archivos largos automáticamente

### Calidad de transcripción baja
- Verificar calidad del audio original
- Usar modelo más grande: `--model medium` o `--model large`
- Especificar idioma correcto: `--language es`

## 📁 Estructura de archivos

```
audio a texto/
├── audio_to_text.py           # Script principal
├── requirements.txt           # Dependencias
├── instalar_dependencias.bat  # Instalador Windows
└── README.md                  # Esta documentación
```

## 🏷️ Idiomas soportados

- `es` - Español
- `en` - Inglés  
- `fr` - Francés
- `de` - Alemán
- `it` - Italiano
- `pt` - Portugués
- Y muchos más...

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

## 🤖 Integración con GPT de OpenAI

Este proyecto incluye una **API REST completa** para integrar con GPTs personalizados de OpenAI.

### 🚀 Configuración para GPT

#### 1. Instalar y ejecutar la API
```bash
# Instalar dependencias de la API
instalar_api.bat

# Iniciar servidor de la API
python iniciar_api.py
```

#### 2. Configurar GPT Builder
1. Ve a [OpenAI GPT Builder](https://chat.openai.com/gpts/editor)
2. Crea un nuevo GPT personalizado
3. En "Configure" → "Actions", sube el archivo `gpt_schema.json`
4. Configura la URL base: `http://localhost:8000` (o tu URL pública)

#### 3. Hacer la API pública (Requerido para GPT)

**Opción A: Ngrok (Desarrollo)**
```bash
# Instalar ngrok desde ngrok.com
ngrok http 8000
# Usar la URL https generada en GPT Builder
```

**Opción B: Railway (Gratuito)**
1. Subir código a GitHub
2. Conectar con Railway.app
3. Desplegar automáticamente
4. Usar URL de Railway en GPT

**Opción C: VPS/Servidor**
```bash
python iniciar_api.py --production --host 0.0.0.0 --port 80
```

#### 4. Instrucciones para GPT
```
Eres un asistente especializado en convertir audios a texto.

CAPACIDADES:
- Transcribir audios de WhatsApp (.ogg)
- Procesar MP3, WAV, M4A y otros formatos
- Aplicar formateo profesional automático
- Soporte multiidioma (español, inglés, francés, etc.)

COMPORTAMIENTO:
1. Pregunta por el idioma si no está claro
2. Sugiere el mejor motor según el tipo de audio
3. Proporciona estadísticas de la transcripción
4. Explica la calidad esperada según el formato

Cuando recibas un audio, usa la API para transcribirlo y presenta el resultado de forma clara.
```

### 📡 Endpoints de la API

- **POST** `/transcribe` - Transcribir archivo de audio
- **GET** `/formats` - Formatos de audio soportados  
- **GET** `/languages` - Idiomas disponibles
- **GET** `/health` - Estado del servicio
- **GET** `/docs` - Documentación interactiva

### 📚 Documentación Completa

Ver `API_DOCUMENTATION.md` para documentación detallada de la API, incluyendo:
- Ejemplos de uso con curl
- Códigos de error
- Configuración de producción
- Monitoreo y logs
- Solución de problemas

### 🔧 Archivos de la API

```
audio a texto/
├── api_server.py              # Servidor FastAPI principal
├── iniciar_api.py            # Script de inicio del servidor
├── instalar_api.bat          # Instalador de dependencias API
├── gpt_schema.json           # Schema OpenAI para GPT Builder
├── API_DOCUMENTATION.md      # Documentación completa
└── requirements.txt          # Dependencias (incluye FastAPI)
```

### ⚡ Inicio Rápido API + GPT

```bash
# 1. Instalar API
instalar_api.bat

# 2. Iniciar servidor
python iniciar_api.py

# 3. En otra terminal, hacer público con ngrok
ngrok http 8000

# 4. Configurar GPT con la URL de ngrok
# 5. ¡Listo! Tu GPT puede transcribir audios
```

---

## 🎯 Casos de Uso

### Uso Tradicional (Línea de comandos)
```bash
python audio_to_text.py audio.ogg --language es
```

### Uso con GPT (API REST)
1. Sube un audio al chat de GPT
2. GPT automáticamente lo transcribe usando la API
3. Recibe texto formateado profesionalmente
4. GPT puede hacer análisis adicional del contenido

---

**¡Disfruta convirtiendo tus audios a texto de forma profesional! 🎉**

**🤖 ¡Ahora también compatible con GPT de OpenAI!**