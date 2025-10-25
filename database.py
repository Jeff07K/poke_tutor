from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey, Table, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# Base de datos SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./manhwa.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Tabla de relación muchos a muchos para géneros
manhwa_genero = Table(
    'manhwa_genero',
    Base.metadata,
    Column('manhwa_id', Integer, ForeignKey('manhwas.id')),
    Column('genero_id', Integer, ForeignKey('generos.id'))
)

class Genero(Base):
    __tablename__ = "generos"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, index=True)
    descripcion = Column(String)
    estado = Column(Boolean, default=True)

class Manhwa(Base):
    __tablename__ = "manhwas"
    
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, index=True)
    autor = Column(String, index=True)
    descripcion = Column(String)
    fecha_publicacion = Column(String)
    estado = Column(Boolean, default=True)
    popularidad = Column(Integer, default=0)
    capitulos = Column(Integer, default=0)
    
    # Relaciones
    generos = relationship("Genero", secondary=manhwa_genero, backref="manhwas")
    traducciones = relationship("Traduccion", back_populates="manhwa")

class Traduccion(Base):
    __tablename__ = "traducciones"
    
    id = Column(Integer, primary_key=True, index=True)
    manhwa_id = Column(Integer, ForeignKey("manhwas.id"))
    idioma = Column(String, index=True)
    estado_traduccion = Column(String)
    fecha_inicio = Column(String)
    fecha_completada = Column(String, nullable=True)
    plataforma = Column(String)
    estado = Column(Boolean, default=True)
    
    # Relación
    manhwa = relationship("Manhwa", back_populates="traducciones")

class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    pais = Column(String)
    idioma_preferido = Column(String)
    estado = Column(Boolean, default=True)

# Crear tablas
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()