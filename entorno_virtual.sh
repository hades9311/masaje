#!/bin/bash

# Nombre del entorno virtual
ENV_NAME="venv"

# Comprobar si Python3 y pip están instalados
if ! command -v python3 &> /dev/null; then
    echo "Python3 no está instalado. Por favor, instálalo primero."
    exit 1
fi

if ! command -v pip3 &> /dev/null; then
    echo "pip no está instalado. Por favor, instálalo primero."
    exit 1
fi

# Crear el entorno virtual
python3 -m venv $ENV_NAME

# Mensaje de éxito
echo "Entorno virtual '$ENV_NAME' creado."

# Instrucciones finales
echo "Para activar el entorno virtual, usa el comando 'source $ENV_NAME/bin/activate'."
echo "Para desactivar el entorno virtual, usa el comando 'deactivate'."
