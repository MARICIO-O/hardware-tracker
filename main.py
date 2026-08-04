from fastapi import FastAPI
from sqlmodel import SQLModel, Field, create_engine, Session, select

class Componente(SQLModel, table=True):
    id:int | None = Field(default=None, primary_key=True)
    nombre: str
    categoria: str
    precio_usd: int

class Build(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    componente_id: int = Field(foreign_key="componente.id")

sqlite_url = "sqlite:///componentes.db"
engine = create_engine(sqlite_url)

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
        return {"error": "Componente no encontrado"}    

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
            componente= session.get(Componente, build.componente_id)
            if not componente:
                return {"error": "Componente no encontrado"}
            
            session.add(build)
            session.commit()
            session.refresh(build)

            return{
                "build": build,
                "precio_total": componente.precio_usd
            }

@app.get("/builds")
def obtener_build():
    with Session(engine) as session:
        builds = session.exec(select(Build)).all()
        return builds