#!/bin/bash

# Script de despliegue automatizado para VPS
# Audio to Text API - Comunsoftia

set -e

echo "🚀 Iniciando despliegue de Audio API en VPS..."
echo "================================================"

# Variables
DOMAIN="audio.comunsoftia.com"
EMAIL="admin@comunsoftia.com"  # Cambiar por email real
APP_DIR="/opt/audio-api"

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Función para verificar si un comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 1. Actualizar sistema
log_info "Actualizando sistema..."
apt update && apt upgrade -y

# 2. Instalar Docker si no existe
if ! command_exists docker; then
    log_info "Instalando Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    systemctl enable docker
    systemctl start docker
    rm get-docker.sh
else
    log_info "Docker ya está instalado"
fi

# 3. Instalar Docker Compose si no existe
if ! command_exists docker-compose; then
    log_info "Instalando Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
else
    log_info "Docker Compose ya está instalado"
fi

# 4. Instalar Certbot para SSL
if ! command_exists certbot; then
    log_info "Instalando Certbot..."
    apt install -y certbot python3-certbot-nginx
else
    log_info "Certbot ya está instalado"
fi

# 5. Crear directorio de aplicación
log_info "Creando directorio de aplicación..."
mkdir -p $APP_DIR
cd $APP_DIR

# 6. Clonar o actualizar repositorio
if [ -d ".git" ]; then
    log_info "Actualizando código..."
    git pull origin main
else
    log_info "Clonando repositorio..."
    git clone https://github.com/comunhost/comunsoftia.git .
fi

# 7. Crear directorio para logs
mkdir -p logs
mkdir -p ssl

# 8. Configurar firewall
log_info "Configurando firewall..."
ufw allow ssh
ufw allow 80
ufw allow 443
ufw --force enable

# 9. Obtener certificado SSL
log_info "Configurando SSL con Let's Encrypt..."
if [ ! -f "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]; then
    # Detener cualquier servicio en puerto 80
    systemctl stop nginx 2>/dev/null || true
    
    # Obtener certificado
    certbot certonly --standalone \
        --preferred-challenges http \
        --email $EMAIL \
        --agree-tos \
        --no-eff-email \
        -d $DOMAIN
else
    log_info "Certificado SSL ya existe"
fi

# 10. Construir y ejecutar contenedores
log_info "Construyendo imagen Docker..."
docker-compose build

log_info "Iniciando servicios..."
docker-compose up -d

# 11. Verificar que los servicios estén ejecutándose
log_info "Verificando servicios..."
sleep 10

if docker-compose ps | grep -q "Up"; then
    log_info "✅ Servicios iniciados correctamente"
else
    log_error "❌ Error al iniciar servicios"
    docker-compose logs
    exit 1
fi

# 12. Configurar renovación automática de SSL
log_info "Configurando renovación automática de SSL..."
cat > /etc/cron.d/certbot-renew << EOF
0 12 * * * /usr/bin/certbot renew --quiet --post-hook "docker-compose -f $APP_DIR/docker-compose.yml restart nginx"
EOF

# 13. Verificar funcionamiento de la API
log_info "Verificando API..."
sleep 5

if curl -f -s "http://localhost:8000/health" > /dev/null; then
    log_info "✅ API funcionando correctamente"
else
    log_warn "⚠️  API no responde en puerto local"
fi

# 14. Mostrar información final
echo ""
echo "================================================"
log_info "🎉 Despliegue completado!"
echo "================================================"
echo ""
echo "📡 URL de la API: https://$DOMAIN"
echo "📚 Documentación: https://$DOMAIN/docs"
echo "🔍 Health Check: https://$DOMAIN/health"
echo ""
echo "📋 Comandos útiles:"
echo "  Ver logs: docker-compose -f $APP_DIR/docker-compose.yml logs -f"
echo "  Reiniciar: docker-compose -f $APP_DIR/docker-compose.yml restart"
echo "  Detener: docker-compose -f $APP_DIR/docker-compose.yml down"
echo ""
echo "🔧 Archivos de configuración en: $APP_DIR"
echo ""

# 15. Configurar auto-inicio
log_info "Configurando auto-inicio del servicio..."
cat > /etc/systemd/system/audio-api.service << EOF
[Unit]
Description=Audio to Text API
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=$APP_DIR
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

systemctl enable audio-api.service
systemctl start audio-api.service

log_info "✅ Servicio configurado para auto-inicio"
echo ""
echo "🎯 ¡La API está lista para usar con tu GPT!"
echo "   Usa esta URL en GPT Builder: https://$DOMAIN"