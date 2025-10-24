# 🚀 Guía de Despliegue en VPS

## 📋 Información del Despliegue

- **Dominio**: https://audio.comunsoftia.com
- **VPS IP**: 212.224.93.149
- **Arquitectura**: Docker + Nginx + Let's Encrypt
- **Puerto API**: 8000 (interno)
- **Puertos públicos**: 80 (HTTP) → 443 (HTTPS)

## 🔧 Arquitectura del Sistema

```
Internet
    ↓
Nginx (443) [SSL/HTTPS]
    ↓
Audio API Container (8000)
    ↓
Python FastAPI + Speech Recognition
```

## 📦 Componentes Desplegados

### Docker Services
- **audio-to-text-api**: Contenedor principal con la API
- **nginx**: Proxy reverso con SSL/HTTPS

### Configuraciones
- **SSL**: Let's Encrypt automático para `audio.comunsoftia.com`
- **Rate Limiting**: 10 requests/segundo por IP
- **File Upload**: Máximo 50MB
- **Auto-restart**: Servicios se reinician automáticamente

## 🛠 Comandos Útiles VPS

### Conectar al VPS
```bash
ssh root@212.224.93.149
# Password: Cornershop1!
```

### Gestión de Servicios
```bash
# Ver estado
cd /opt/audio-api
docker-compose ps

# Ver logs en tiempo real
docker-compose logs -f

# Reiniciar servicios
docker-compose restart

# Parar servicios
docker-compose down

# Iniciar servicios
docker-compose up -d

# Reconstruir imagen
docker-compose build --no-cache
docker-compose up -d
```

### Monitoreo
```bash
# Logs de Nginx
docker-compose logs nginx

# Logs de API
docker-compose logs audio-to-text-api

# Verificar SSL
curl -I https://audio.comunsoftia.com/health

# Verificar API
curl https://audio.comunsoftia.com/health
```

## 🔒 Seguridad Implementada

### SSL/HTTPS
- Certificado Let's Encrypt válido
- Renovación automática cada día 12:00
- Redirección HTTP → HTTPS automática

### Rate Limiting
- 10 requests/segundo por IP
- Burst de 20 requests permitido
- Solo en endpoints de API (no en /health)

### Headers de Seguridad
- X-Frame-Options: SAMEORIGIN
- X-XSS-Protection: 1; mode=block
- X-Content-Type-Options: nosniff
- Content-Security-Policy configurado

### Firewall
```bash
# Puertos abiertos
ufw status
# 22/tcp (SSH)
# 80/tcp (HTTP)
# 443/tcp (HTTPS)
```

## 📊 Endpoints Disponibles

### Producción (HTTPS)
- **Base**: https://audio.comunsoftia.com
- **API Docs**: https://audio.comunsoftia.com/docs
- **Health**: https://audio.comunsoftia.com/health
- **Transcribe**: https://audio.comunsoftia.com/transcribe

### Testing
```bash
# Health check
curl https://audio.comunsoftia.com/health

# Upload test (necesita archivo)
curl -X POST "https://audio.comunsoftia.com/transcribe" \
  -F "audio_file=@test.ogg" \
  -F "language=es"
```

## 🔄 Actualizaciones de Código

### Desde GitHub
```bash
# En el VPS
cd /opt/audio-api
git pull origin main
docker-compose build
docker-compose up -d
```

### Manual
```bash
# Copiar archivos nuevos al VPS
# Luego reconstruir
docker-compose build --no-cache
docker-compose up -d
```

## 🚨 Troubleshooting

### API no responde
```bash
# Verificar servicios
docker-compose ps

# Ver logs
docker-compose logs

# Reiniciar
docker-compose restart
```

### SSL expira
```bash
# Renovar manualmente
certbot renew
docker-compose restart nginx
```

### Problemas de dominio
```bash
# Verificar DNS
nslookup audio.comunsoftia.com

# Verificar conectividad
curl -I http://audio.comunsoftia.com
```

### Logs detallados
```bash
# Logs completos
docker-compose logs --tail=100

# Solo errores
docker-compose logs | grep -i error

# Logs de un servicio específico
docker-compose logs audio-to-text-api
```

## 📈 Monitoreo y Mantenimiento

### Renovación SSL Automática
- **Cron job**: Diario a las 12:00
- **Comando**: `certbot renew --quiet`
- **Post-hook**: Reinicia nginx automáticamente

### Backup de Configuración
```bash
# Backup de configuraciones
cd /opt/audio-api
tar -czf backup-$(date +%Y%m%d).tar.gz \
  docker-compose.yml nginx.conf Dockerfile

# Restaurar desde backup
tar -xzf backup-YYYYMMDD.tar.gz
```

### Logs de Sistema
```bash
# Logs del sistema Docker
journalctl -u docker

# Logs del servicio audio-api
journalctl -u audio-api
```

## 🎯 Para GPT Builder

### URL de Producción
```
https://audio.comunsoftia.com
```

### Schema File
- Archivo: `gpt_schema.json`
- Ya configurado con URL de producción
- Listo para subir a GPT Builder

### Test en GPT
1. Configurar GPT con el schema
2. Subir un audio de prueba
3. Verificar transcripción
4. ¡Listo para usar!

---

## 📞 Contacto de Emergencia

Si hay problemas críticos:
1. Conectar al VPS: `ssh root@212.224.93.149`
2. Verificar servicios: `docker-compose ps`
3. Ver logs: `docker-compose logs`
4. Reiniciar si es necesario: `docker-compose restart`

**🎉 ¡Tu API está ejecutándose en producción con HTTPS!**