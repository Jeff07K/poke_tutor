from pydantic import BaseModel
from typing import List, Optional

class GeneroBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None

class GeneroCreate(GeneroBase):
    pass

class Genero(GeneroBase):
    id: int
    estado: bool
    
    class Config:
        from_attributes = True

class ManhwaBase(BaseModel):
    titulo: str
    autor: str
    descripcion: Optional[str] = None
    fecha_publicacion: str
    popularidad: int = 0
    capitulos: int = 0

class ManhwaCreate(ManhwaBase):
    generos_ids: List[int] = []

class Manhwa(ManhwaBase):
    id: int
    estado: bool
    generos: List[Genero] = []
    
    class Config:
        from_attributes = True

class TraduccionBase(BaseModel):
    idioma: str
    estado_traduccion: str
    fecha_inicio: str
    plataforma: str

class TraduccionCreate(TraduccionBase):
    manhwa_id: int

class Traduccion(TraduccionBase):
    id: int
    manhwa_id: int
    fecha_completada: Optional[str] = None
    estado: bool
    
    class Config:
        from_attributes = True

class UsuarioBase(BaseModel):
    nombre: str
    email: str
    pais: str
    idioma_preferido: str

class UsuarioCreate(UsuarioBase):
    pass

class Usuario(UsuarioBase):
    id: int
    estado: bool
    
    class Config:
        from_attributes = True

class FiltroManhwa(BaseModel):
    genero: Optional[str] = None
    autor: Optional[str] = None
    popularidad_min: Optional[int] = None
    estado_traduccion: Optional[str] = None