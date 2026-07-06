from fastapi import FastAPI
from pydantic import BaseModel

from pipeline import obtener_ejercicio_json

app = FastAPI()


class Consulta(BaseModel):
    consulta: str


@app.post("/ejercicio")
def ejercicio(data: Consulta):

    resultado = obtener_ejercicio_json(data.consulta)

    return {
        "consulta": data.consulta,
        "resultado": resultado
    }
