from fastapi import FastAPI
from pydantic import BaseModel

from pipeline import obtener_ejercicio_json
from contextualizador import contextualizar_ejercicio_ia
from grafo import CONCEPTOS


app = FastAPI()


# =========================================================
# MODELO DE PETICIÓN: BÚSQUEDA DE EJERCICIO
# =========================================================

class ConsultaEjercicio(BaseModel):

    dominios: list[str]

    conceptos: list[str]

    dificultad: str

    solucion: bool = False


# =========================================================
# MODELO DE PETICIÓN: CONTEXTUALIZACIÓN
# =========================================================

class ContextualizacionEjercicio(BaseModel):

    ejercicio: dict

    contexto: str

    solucion: bool = False


# =========================================================
# ENDPOINT PRINCIPAL
# =========================================================

@app.post("/ejercicio")
def ejercicio(data: ConsultaEjercicio):

    print("\n===== PETICIÓN DE EJERCICIO =====")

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

    print("\n===== RESULTADO =====")
    print(resultado)

    return resultado


# =========================================================
# ENDPOINT DE CONTEXTUALIZACIÓN MEDIANTE IA
# =========================================================

@app.post("/ejercicio/contextualizar")
def contextualizar_ejercicio(
    data: ContextualizacionEjercicio
):

    print("\n===== CONTEXTUALIZACIÓN =====")

    print(
        "EJERCICIO:",
        data.ejercicio.get("id")
    )

    print(
        "CONTEXTO:",
        data.contexto
    )

    print(
        "SOLUCION:",
        data.solucion
    )

    if not data.ejercicio:

        return {
            "error":
                "No se ha proporcionado ningún ejercicio."
        }

    if not data.contexto.strip():

        return {
            "error":
                "Debe especificarse un contexto."
        }

    # -----------------------------------------------------
    # Generar variante mediante IA
    # -----------------------------------------------------

    variante = contextualizar_ejercicio_ia(
        ejercicio=data.ejercicio,
        contexto=data.contexto,
        incluir_solucion=data.solucion
    )

    # -----------------------------------------------------
    # Añadir los datos del ejercicio original
    # -----------------------------------------------------

    resultado = {
        "id": data.ejercicio["id"],

        "concepto_principal":
            data.ejercicio["concepto_principal"],

        "dominio":
            data.ejercicio["dominio"],

        "dificultad":
            data.ejercicio["dificultad"],

        "relevancia":
            data.ejercicio.get("relevancia"),

        "conceptos":
            data.ejercicio["conceptos"],

        "enunciado":
            variante["enunciado"],

        "codigo_inicial":
            variante.get(
                "codigo_inicial",
                data.ejercicio.get("codigo_inicial")
            ),

        "solucion":
            variante.get("solucion")
            if data.solucion
            else None,

        "contexto":
            data.contexto
    }

    print("\n===== RESULTADO CONTEXTUALIZADO =====")

    print(resultado)

    return resultado


# =========================================================
# DOMINIOS DISPONIBLES
# =========================================================

@app.get("/dominios")
def obtener_dominios():

    return list(
        CONCEPTOS.keys()
    )


# =========================================================
# CONCEPTOS DE UN DOMINIO
# =========================================================

@app.get("/conceptos/{dominio}")
def obtener_conceptos(
    dominio: str
):

    return CONCEPTOS.get(
        dominio,
        []
    )