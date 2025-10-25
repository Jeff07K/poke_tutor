# Mapa de Endpoints - Sistema de Análisis de Manhwa

## Endpoints Principales

### Raíz
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Información general de la API |

### Manhwas
| Método | Endpoint | Descripción | Parámetros |
|--------|----------|-------------|------------|
| GET | `/manhwas/` | Listar todos | `skip`, `limit`, `estado` |
| **GET** | **`/manhwas/filtrar/`** | **Filtrar por atributos** | `genero`, `autor`, `popularidad_min` |
| **GET** | **`/manhwas/buscar/{titulo}`** | **Buscar por título** | `titulo` |
| GET | `/manhwas/{id}` | Obtener por ID | `id` |
| POST | `/manhwas/` | Crear nuevo | `ManhwaCreate` |
| PUT | `/manhwas/{id}` | Actualizar | `id`, `ManhwaCreate` |
| **DELETE** | **`/manhwas/{id}`** | **Eliminar (cambio estado)** | `id` |

### Traducciones
| Método | Endpoint | Descripción | Parámetros |
|--------|----------|-------------|------------|
| GET | `/traducciones/` | Listar todas | `idioma`, `estado_traduccion` |
| POST | `/traducciones/` | Crear nueva | `TraduccionCreate` |

### Géneros
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/generos/` | Listar todos |
| POST | `/generos/` | Crear nuevo |

### Análisis
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/analisis/popularidad` | Popularidad por género |
| GET | `/analisis/traducciones` | Estado de traducciones |
| GET | `/analisis/estadisticas` | Estadísticas generales |

## Relaciones Implementadas
- **1:N**: Manhwa ↔ Traducciones
- **N:N**: Manhwa ↔ Géneros

## Características Cumplidas
✅ **2+ modelos de datos**  
✅ **Eliminación con histórico** (campo `estado`)  
✅ **Endpoint para filtrar por atributos**  
✅ **Búsqueda por atributo diferente al ID**  
✅ **Mapa de endpoints completo**  
✅ **Manejo de excepciones**  
✅ **Relaciones 1:N y N:N**  
✅ **Documentación automática** (/docs)