from fastapi import FastAPI
from pydantic import BaseModel

from pipeline import obtener_ejercicio_json
from grafo import CONCEPTOS

app = FastAPI()


# ==========================================
# MODELO DE PETICIÓN
# ==========================================

class ConsultaEjercicio(BaseModel):
    dominios: list[str]
    conceptos: list[str]
    dificultad: str
    solucion: bool = False


# ==========================================
# ENDPOINT PRINCIPAL
# ==========================================

@app.post("/ejercicio")
def ejercicio(data: ConsultaEjercicio):

    print("DOMINIOS:", data.dominios)
    print("CONCEPTOS:", data.conceptos)
    print("DIFICULTAD:", data.dificultad)
    print("SOLUCION:", data.solucion)

    resultado = obtener_ejercicio_json(
        data.dominios,
        data.conceptos,
        data.dificultad,
        data.solucion
    )

    print(resultado)

    return resultado


# ==========================================
# DOMINIOS DISPONIBLES
# ==========================================

@app.get("/dominios")
def obtener_dominios():
    return list(CONCEPTOS.keys())


# ==========================================
# CONCEPTOS DE UN DOMINIO
# ==========================================

@app.get("/conceptos/{dominio}")
def obtener_conceptos(dominio: str):

    return CONCEPTOS.get(dominio, [])