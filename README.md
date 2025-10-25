# Sistema de Análisis de Manhwa

API desarrollada con FastAPI para el análisis y visualización de la influencia global del Manhwa.

## 🚀 Características

- Gestión completa de manhwas, traducciones y géneros
- Análisis de popularidad y tendencias
- Sistema de filtros y búsquedas avanzadas
- Eliminación con histórico (soft delete)
- Relaciones 1:N y N:N
- Documentación automática

## 📋 Requisitos

- Python 3.8+
- Dependencias listadas en `requirements.txt`

## 🔧 Instalación

```bash
# Clonar repositorio
git clone [url-del-repositorio]

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar servidor
uvicorn main:app --reload