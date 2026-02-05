#!/usr/bin/env bash

echo "=== Iniciando build para Render ==="

# Instalar dependencias
echo "Instalando dependencias..."
pip install -r requirements.txt

# Aplicar migraciones
echo "Aplicando migraciones de base de datos..."
python manage.py migrate

# Recopilar archivos estáticos
echo "Recopilando archivos estáticos..."
python manage.py collectstatic --noinput

echo "=== Build completado con éxito ==="