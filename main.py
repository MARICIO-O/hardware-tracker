from fastapi import FastAPI
from sqlmodel import SQLModel, Field, create_engine, Session, select
from fastapi import HTTPException
import os
from dotenv import load_dotenv

class Componente(SQLModel, table=True):
    id:int | None = Field(default=None, primary_key=True)
    nombre: str
    categoria: str
    precio_usd: int

class Build(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str

class BuildComponente(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    build_id: int = Field(foreign_key="build.id")
    componente_id: int = Field(foreign_key="componente.id")   

load_dotenv()

database_url = os.getenv("DATABASE_URL")
engine = create_engine(database_url)

app = FastAPI()

@app.get("/")
def inicio():
    return {"mensaje": "El servidor esta vivo"}

# ---- Crear las tablas en la base de datos ----
SQLModel.metadata.create_all(engine)

# ---- Migracion: si la base esta vacia, carga los 3 componentes iniciales ----
with Session(engine) as session:
    resultado = session.exec(select(Componente)).first()
    if not resultado:
        componentes_iniciales=[
            Componente(nombre="RTX4060", categoria="GPU", precio_usd=320),
            Componente(nombre="Ryzen 5 5600x", categoria="CPU", precio_usd=210),
            Componente(nombre="RAM 16GB DDR4", categoria="RAM", precio_usd=55),
        ]
        session.add_all(componentes_iniciales)
        session.commit() 

@app.get("/componentes")
def get_componentes():
     with Session(engine) as session:
         componentes = session.exec(select(Componente)).all()
         return componentes

@app.get("/componentes/{id_componente}")
def obtener_componente_por_id(id_componente: int):
    with Session(engine) as session:
        componente = session.get(Componente, id_componente)
        if componente:
            return componente
        raise HTTPException(status_code=404, detail="Componente no encontrado")   

@app.post("/componentes")
def crear_componente(componente: Componente):
    with Session(engine) as session:
        session.add(componente)
        session.commit()
        session.refresh(componente)
        return componente

@app.post("/builds")
def crear_build(build: Build):
        with Session(engine) as session:
            session.add(build)
            session.commit()
            session.refresh(build)
            return build
        
@app.get("/builds")
def obtener_build():
    with Session(engine) as session:
        builds = session.exec(select(Build)).all()
        return builds

@app.post("/builds/{build_id}/componentes/{componente_id}")
def agregar_componente_a_build(build_id: int, componente_id: int):
    with Session(engine) as session:
        build = session.get(Build, build_id)
        componente = session.get(Componente, componente_id)
        if not build or not componente:
            raise HTTPException(status_code=404, detail="Componente no encontrado")

        relaciones_existentes = session.exec(
            select(BuildComponente).where(BuildComponente.build_id == build_id)
        ).all()

        for r in relaciones_existentes:
            componente_existente = session.get(Componente, r.componente_id)
            if componente_existente.categoria == componente.categoria:
                raise HTTPException(status_code=400, detail=f"Ya existe un componente de la categoria {componente.categoria} en esta build")

        relacion = BuildComponente(build_id=build_id, componente_id=componente_id)
        session.add(relacion)
        session.commit()
        session.refresh(relacion)
        return relacion    

@app.get("/builds/{build_id}/detalle")
def obtener_detalle_build(build_id: int):
    with Session(engine) as session:
        build = session.get(Build, build_id)
        if not build:
            raise HTTPException(status_code=404, detail="Build no encontrada")

        relaciones = session.exec(
            select(BuildComponente).where(BuildComponente.build_id == build_id)
        ).all()

        lista_componentes = []
        for relacion in relaciones:
            componente = session.get(Componente, relacion.componente_id)
            lista_componentes.append(componente)
        
        return {"build": build, "componentes": lista_componentes}

@app.get("/builds/{build_id}/precio_total")
def obtener_precio_total(build_id: int):
    with Session(engine) as session:
        build = session.get(Build,build_id)
        if not build:
            raise HTTPException(status_code=404, detail="Build no encontrada")
        
        relaciones = session.exec(
            select(BuildComponente).where(BuildComponente.build_id == build_id)
        ).all()

        suma = 0
        for relacion in relaciones:
            componente = session.get(Componente, relacion.componente_id)
            suma += componente.precio_usd

        return {"build": build.nombre, "precio_total":suma}

@app.delete("/builds/{build_id}/componentes/{componente_id}")
def eliminar_componente_de_build(build_id: int, componente_id: int):
    with Session(engine) as session:
        relacion = session.exec(
            select(BuildComponente).where(
                BuildComponente.build_id == build_id,
                BuildComponente.componente_id == componente_id
            )
        ).first()

        if relacion:
            session.delete(relacion)
            session.commit()
            return {"mensaje": "Componente eliminado del build"}
        else:
            raise HTTPException(status_code=404, detail="El componente no esta relacionado con esta build")

@app.put("/componentes/{componente_id}")
def actualizar_componente(componente_id: int, datos_nuevos: Componente):
    with Session(engine) as session:
        componente = session.get(Componente, componente_id)
        if not componente:
            raise HTTPException(status_code=404, detail="Componente no encontrado")

        componente.nombre = datos_nuevos.nombre
        componente.categoria = datos_nuevos.categoria
        componente.precio_usd = datos_nuevos. precio_usd

        session.commit()
        session.refresh(componente)
        return componente

@app.delete("/componentes/{componente_id}")
def eliminar_componente(componente_id: int):
    with Session(engine) as session:
        componente = session.get(Componente,componente_id)
        if not componente:
            raise HTTPException(status_code=404, detail="Componente no encontrado")
 
        relaciones = session.exec(
            select(BuildComponente).where(BuildComponente.componente_id == componente_id)
        ).all()

        cantidad_relaciones = len(relaciones)

        for r in relaciones:
            session.delete(r)

        session.delete(componente)
        session.commit()

        return {"mensaje": f"Componente eliminado junto con {cantidad_relaciones} relacione(es) de build"}