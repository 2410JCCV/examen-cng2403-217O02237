# Imagen oficial ligera de Nginx
FROM nginx:alpine

LABEL org.opencontainers.image.title="portal-analisis-comercial" \
      org.opencontainers.image.description="Portal de analisis comercial para el examen CNG2403" \
      org.opencontainers.image.authors="Juan Carlos Carrillo Viveros" \
      org.opencontainers.image.version="1.0.0" \
      exam.matricula="217O02237"

# Sustituye la pagina por defecto por el portal del examen
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80

# La imagen base ya define el comando de arranque de Nginx
