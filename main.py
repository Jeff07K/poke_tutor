from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import database
import models
from database import SessionLocal, engine, create_tables

# Crear tablas
create_tables()

app = FastAPI(
    title="Sistema de Análisis de Manhwa",
    description="API para análisis y visualización de la influencia global del Manhwa",
    version="1.0.0"
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Datos iniciales
@app.on_event("startup")
def startup():
    db = SessionLocal()
    try:
        # Crear géneros iniciales
        generos = ["Acción", "Romance", "Fantasia", "Drama", "Comedia", "Aventura", "Terror", "Ciencia Ficción"]
        for gen in generos:
            if not db.query(database.Genero).filter(database.Genero.nombre == gen).first():
                db.add(database.Genero(nombre=gen))
        
        # Crear algunos manhwas de ejemplo
        if not db.query(database.Manhwa).first():
            manhwas_ejemplo = [
                database.Manhwa(
                    titulo="Solo Leveling",
                    autor="Chugong",
                    descripcion="Un cazador débil se vuelve el más fuerte",
                    fecha_publicacion="2018",
                    popularidad=95,
                    capitulos=179
                ),
                database.Manhwa(
                    titulo="True Beauty",
                    autor="Yaongyi", 
                    descripcion="Una chica descubre el poder del maquillaje",
                    fecha_publicacion="2018",
                    popularidad=88,
                    capitulos=200
                ),
                database.Manhwa(
                    titulo="Tower of God",
                    autor="SIU",
                    descripcion="Un joven escala una torre misteriosa",
                    fecha_publicacion="2010",
                    popularidad=92,
                    capitulos=550
                )
            ]
            db.add_all(manhwas_ejemplo)
            db.commit()
            
            # Asignar géneros
            accion = db.query(database.Genero).filter(database.Genero.nombre == "Acción").first()
            fantasia = db.query(database.Genero).filter(database.Genero.nombre == "Fantasia").first()
            romance = db.query(database.Genero).filter(database.Genero.nombre == "Romance").first()
            drama = db.query(database.Genero).filter(database.Genero.nombre == "Drama").first()
            aventura = db.query(database.Genero).filter(database.Genero.nombre == "Aventura").first()
            
            manhwas_ejemplo[0].generos.extend([accion, fantasia])
            manhwas_ejemplo[1].generos.extend([romance, drama])
            manhwas_ejemplo[2].generos.extend([accion, fantasia, aventura])
            db.commit()
            
            # Crear algunas traducciones de ejemplo
            traducciones_ejemplo = [
                database.Traduccion(
                    manhwa_id=1,
                    idioma="Inglés",
                    estado_traduccion="completa",
                    fecha_inicio="2018-03-01",
                    fecha_completada="2024-01-15",
                    plataforma="Webtoon"
                ),
                database.Traduccion(
                    manhwa_id=1,
                    idioma="Español",
                    estado_traduccion="en_progreso",
                    fecha_inicio="2020-06-01",
                    plataforma="Tappytoon"
                ),
                database.Traduccion(
                    manhwa_id=2,
                    idioma="Inglés", 
                    estado_traduccion="completa",
                    fecha_inicio="2018-08-01",
                    fecha_completada="2023-12-01",
                    plataforma="Webtoon"
                )
            ]
            db.add_all(traducciones_ejemplo)
            db.commit()
            
    except Exception as e:
        print(f"Error en startup: {e}")
    finally:
        db.close()

# ENDPOINTS PRINCIPALES

@app.get("/")
def read_root():
    return {
        "message": "Sistema de Análisis de Manhwa - API",
        "version": "1.0.0",
        "endpoints_principales": {
            "manhwas": "/manhwas",
            "traducciones": "/traducciones", 
            "generos": "/generos",
            "analisis": "/analisis/popularidad"
        },
        "documentacion": "/docs"
    }

# CRUD MANHWAS

@app.post("/manhwas/", response_model=models.Manhwa)
def crear_manhwa(manhwa: models.ManhwaCreate, db: Session = Depends(get_db)):
    db_manhwa = database.Manhwa(
        titulo=manhwa.titulo,
        autor=manhwa.autor,
        descripcion=manhwa.descripcion,
        fecha_publicacion=manhwa.fecha_publicacion,
        popularidad=manhwa.popularidad,
        capitulos=manhwa.capitulos
    )
    db.add(db_manhwa)
    db.commit()
    db.refresh(db_manhwa)
    
    for genero_id in manhwa.generos_ids:
        genero = db.query(database.Genero).filter(database.Genero.id == genero_id).first()
        if genero:
            db_manhwa.generos.append(genero)
    
    db.commit()
    db.refresh(db_manhwa)
    return db_manhwa

@app.get("/manhwas/", response_model=List[models.Manhwa])
def listar_manhwas(
    skip: int = 0, 
    limit: int = 100,
    estado: Optional[bool] = True,
    db: Session = Depends(get_db)
):
    manhwas = db.query(database.Manhwa).filter(database.Manhwa.estado == estado).offset(skip).limit(limit).all()
    return manhwas

# ENDPOINT PARA FILTRAR POR ATRIBUTOS (Criterio 6)
@app.get("/manhwas/filtrar/")
def filtrar_manhwas(
    genero: Optional[str] = Query(None, description="Filtrar por género"),
    autor: Optional[str] = Query(None, description="Filtrar por autor"),
    popularidad_min: Optional[int] = Query(None, ge=0, le=100, description="Popularidad mínima"),
    db: Session = Depends(get_db)
):
    query = db.query(database.Manhwa).filter(database.Manhwa.estado == True)
    
    if genero:
        query = query.join(database.Manhwa.generos).filter(database.Genero.nombre.ilike(f"%{genero}%"))
    
    if autor:
        query = query.filter(database.Manhwa.autor.ilike(f"%{autor}%"))
    
    if popularidad_min is not None:
        query = query.filter(database.Manhwa.popularidad >= popularidad_min)
    
    resultados = query.all()
    return resultados

# BÚSQUEDA POR ATRIBUTO DIFERENTE AL ID (Criterio 7)
@app.get("/manhwas/buscar/{titulo}", response_model=List[models.Manhwa])
def buscar_por_titulo(titulo: str, db: Session = Depends(get_db)):
    resultados = db.query(database.Manhwa).filter(
        database.Manhwa.titulo.ilike(f"%{titulo}%"),
        database.Manhwa.estado == True
    ).all()
    
    if not resultados:
        raise HTTPException(status_code=404, detail="No se encontraron manhwas con ese título")
    
    return resultados

@app.get("/manhwas/{manhwa_id}", response_model=models.Manhwa)
def obtener_manhwa(manhwa_id: int, db: Session = Depends(get_db)):
    manhwa = db.query(database.Manhwa).filter(database.Manhwa.id == manhwa_id).first()
    if manhwa is None:
        raise HTTPException(status_code=404, detail="Manhwa no encontrado")
    return manhwa

@app.put("/manhwas/{manhwa_id}", response_model=models.Manhwa)
def actualizar_manhwa(manhwa_id: int, manhwa: models.ManhwaCreate, db: Session = Depends(get_db)):
    db_manhwa = db.query(database.Manhwa).filter(database.Manhwa.id == manhwa_id).first()
    if db_manhwa is None:
        raise HTTPException(status_code=404, detail="Manhwa no encontrado")
    
    for key, value in manhwa.dict().items():
        if key != "generos_ids":
            setattr(db_manhwa, key, value)
    
    db.commit()
    db.refresh(db_manhwa)
    return db_manhwa

# ELIMINACIÓN CON HISTÓRICO (Criterio 5)
@app.delete("/manhwas/{manhwa_id}")
def eliminar_manhwa(manhwa_id: int, db: Session = Depends(get_db)):
    manhwa = db.query(database.Manhwa).filter(database.Manhwa.id == manhwa_id).first()
    if manhwa is None:
        raise HTTPException(status_code=404, detail="Manhwa no encontrado")
    
    manhwa.estado = False
    db.commit()
    return {"message": "Manhwa marcado como inactivo (eliminación lógica)"}

# CRUD TRADUCCIONES

@app.post("/traducciones/", response_model=models.Traduccion)
def crear_traduccion(traduccion: models.TraduccionCreate, db: Session = Depends(get_db)):
    manhwa = db.query(database.Manhwa).filter(database.Manhwa.id == traduccion.manhwa_id).first()
    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa no encontrado")
    
    db_traduccion = database.Traduccion(
        manhwa_id=traduccion.manhwa_id,
        idioma=traduccion.idioma,
        estado_traduccion=traduccion.estado_traduccion,
        fecha_inicio=traduccion.fecha_inicio,
        plataforma=traduccion.plataforma
    )
    db.add(db_traduccion)
    db.commit()
    db.refresh(db_traduccion)
    return db_traduccion

@app.get("/traducciones/", response_model=List[models.Traduccion])
def listar_traducciones(
    idioma: Optional[str] = None,
    estado_traduccion: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(database.Traduccion).filter(database.Traduccion.estado == True)
    
    if idioma:
        query = query.filter(database.Traduccion.idioma.ilike(f"%{idioma}%"))
    
    if estado_traduccion:
        query = query.filter(database.Traduccion.estado_traduccion == estado_traduccion)
    
    return query.all()

# CRUD GÉNEROS

@app.get("/generos/", response_model=List[models.Genero])
def listar_generos(db: Session = Depends(get_db)):
    return db.query(database.Genero).filter(database.Genero.estado == True).all()

@app.post("/generos/", response_model=models.Genero)
def crear_genero(genero: models.GeneroCreate, db: Session = Depends(get_db)):
    db_genero = database.Genero(
        nombre=genero.nombre,
        descripcion=genero.descripcion
    )
    db.add(db_genero)
    db.commit()
    db.refresh(db_genero)
    return db_genero

# ENDPOINTS DE ANÁLISIS

@app.get("/analisis/popularidad")
def analizar_popularidad(db: Session = Depends(get_db)):
    from sqlalchemy import func
    
    resultados = db.query(
        database.Genero.nombre,
        func.avg(database.Manhwa.popularidad).label('popularidad_promedio'),
        func.count(database.Manhwa.id).label('total_manhwas')
    ).join(database.Manhwa.generos).group_by(database.Genero.nombre).all()
    
    return {
        "analisis_popularidad": [
            {
                "genero": r.nombre,
                "popularidad_promedio": round(r.popularidad_promedio, 2),
                "total_manhwas": r.total_manhwas
            }
            for r in resultados
        ]
    }

@app.get("/analisis/traducciones")
def analizar_traducciones(db: Session = Depends(get_db)):
    from sqlalchemy import func
    
    resultados = db.query(
        database.Traduccion.idioma,
        database.Traduccion.estado_traduccion,
        func.count(database.Traduccion.id).label('total')
    ).group_by(database.Traduccion.idioma, database.Traduccion.estado_traduccion).all()
    
    return {
        "analisis_traducciones": [
            {
                "idioma": r.idioma,
                "estado": r.estado_traduccion,
                "total": r.total
            }
            for r in resultados
        ]
    }

@app.get("/analisis/estadisticas")
def estadisticas_generales(db: Session = Depends(get_db)):
    from sqlalchemy import func
    
    total_manhwas = db.query(database.Manhwa).filter(database.Manhwa.estado == True).count()
    total_traducciones = db.query(database.Traduccion).filter(database.Traduccion.estado == True).count()
    total_generos = db.query(database.Genero).filter(database.Genero.estado == True).count()
    
    popularidad_promedio = db.query(func.avg(database.Manhwa.popularidad)).scalar() or 0
    
    return {
        "estadisticas_generales": {
            "total_manhwas": total_manhwas,
            "total_traducciones": total_traducciones,
            "total_generos": total_generos,
            "popularidad_promedio": round(popularidad_promedio, 2)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)