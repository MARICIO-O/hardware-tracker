from fastapi import FastAPI

app = FastAPI()

componentes = [
    {"id": 1, "nombre": "RTX 4060", "categoria": "GPU", "precio_usd": 320},
    {"id": 2, "nombre": "Ryzen 5 7600", "categoria": "CPU", "precio_usd": 210},
    {"id": 3, "nombre": "RAM 16 DDR5", "categoria": "RAM", "precio_usd": 55},
]

@app.get("/")
def inicio():
    return {"mensaje": "El servidor esta vivo"}

@app.get("/componentes")
def obtener_componentes():
    return componentes

@app.get("/componentes/{id_componente}")
def obtener_componente_por_id(id_componente: int):
    for componente in componentes:
        if componente["id"] == id_componente:
            return componente
    return {"error": "Componente no encontrado"}