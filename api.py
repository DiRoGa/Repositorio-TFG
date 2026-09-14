from fastapi import FastAPI
from pydantic import BaseModel

from pipeline import obtener_ejercicio_json
from grafo import CONCEPTOS


# =========================================================
# CONFIGURACIÓN DE LA API
# =========================================================

app = FastAPI()


# =========================================================
# MODELOS DE DATOS
# =========================================================

class ConsultaEjercicio(BaseModel):
    """
    Datos recibidos desde Streamlit para solicitar
    un ejercicio.
    """

    dominios: list[str]

    conceptos: list[str]

    solucion: bool = False

    # Tipo de ejercicio:
    # - "normal"  -> ejercicios de práctica
    # - "examen"  -> ejercicios de examen
    # - None      -> cualquier tipo
    tipo: str | None = None


class ConsultaContextualizacion(BaseModel):
    """
    Datos recibidos para generar una variante
    contextualizada mediante IA.
    """

    ejercicio: dict

    contexto: str

    solucion: bool = False


# =========================================================
# BÚSQUEDA DE EJERCICIOS
# =========================================================

@app.post("/ejercicio")
def ejercicio(data: ConsultaEjercicio):

    print("\n===== NUEVA CONSULTA =====")

    print(
        "DOMINIOS:",
        data.dominios
    )

    print(
        "CONCEPTOS:",
        data.conceptos
    )

    print(
        "TIPO:",
        data.tipo
    )

    print(
        "SOLUCION:",
        data.solucion
    )


    # -----------------------------------------------------
    # Obtener ejercicio mediante el pipeline
    # -----------------------------------------------------

    resultado = obtener_ejercicio_json(
        data.dominios,
        data.conceptos,
        data.solucion,
        data.tipo
    )


    print("\n===== RESULTADO =====")

    print(resultado)


    return resultado


# =========================================================
# OBTENER DOMINIOS
# =========================================================

@app.get("/dominios")
def obtener_dominios():

    return list(
        CONCEPTOS.keys()
    )


# =========================================================
# OBTENER CONCEPTOS DE UN DOMINIO
# =========================================================

@app.get("/conceptos/{dominio}")
def obtener_conceptos(
        dominio: str):

    return CONCEPTOS.get(
        dominio,
        []
    )


# =========================================================
# CONTEXTUALIZACIÓN MEDIANTE IA
# =========================================================

@app.post("/ejercicio/contextualizar")
def contextualizar_ejercicio(
        data: ConsultaContextualizacion):

    from contextualizador import contextualizar_ejercicio_ia as contextualizar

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


    # -----------------------------------------------------
    # Generar variante mediante IA
    # -----------------------------------------------------

    variante = contextualizar(
        data.ejercicio,
        data.contexto,
        data.solucion
    )


    # -----------------------------------------------------
    # Comprobar errores
    # -----------------------------------------------------

    if "error" in variante:

        return variante


    # -----------------------------------------------------
    # Mantener los datos originales del ejercicio
    # -----------------------------------------------------

    resultado = {

        "id":
            data.ejercicio["id"],

        "concepto_principal":
            data.ejercicio[
                "concepto_principal"
            ],

        "dominio":
            data.ejercicio[
                "dominio"
            ],

        "tipo":
            data.ejercicio.get(
                "tipo",
                "normal"
            ),

        "relevancia":
            data.ejercicio.get(
                "relevancia"
            ),

        "conceptos":
            data.ejercicio[
                "conceptos"
            ],

        "enunciado":
            variante[
                "enunciado"
            ],

        "codigo_inicial":
            variante.get(
                "codigo_inicial",
                data.ejercicio.get(
                    "codigo_inicial"
                )
            ),

        "solucion":
            variante.get(
                "solucion"
            )
            if data.solucion
            else None,

        "contexto":
            data.contexto
    }


    return resultado