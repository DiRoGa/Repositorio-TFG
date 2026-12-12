from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from contextualizador import contextualizar_ejercicio_ia


app = FastAPI(
    title="API de contextualización de ejercicios",
    description="Genera variantes contextualizadas mediante Ollama y Mistral.",
    version="1.0.0",
)


class ConsultaContextualizacion(BaseModel):
    ejercicio: dict
    contexto: str = Field(min_length=1, max_length=500)
    solucion: bool = False


@app.get("/")
def estado():
    return {
        "estado": "ok",
        "servicio": "API de contextualización",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ejercicio/contextualizar")
def contextualizar_ejercicio(data: ConsultaContextualizacion):
    try:
        variante = contextualizar_ejercicio_ia(
            data.ejercicio,
            data.contexto,
            data.solucion,
        )

        if not isinstance(variante, dict):
            raise HTTPException(
                status_code=500,
                detail="El contextualizador ha devuelto un resultado inesperado.",
            )

        if "error" in variante:
            raise HTTPException(status_code=502, detail=variante["error"])

        ejercicio = data.ejercicio

        return {
            "id": ejercicio.get("id"),
            "concepto_principal": ejercicio.get("concepto_principal"),
            "dominio": ejercicio.get("dominio"),
            "tipo": ejercicio.get("tipo", "normal"),
            "relevancia": ejercicio.get("relevancia"),
            "conceptos": ejercicio.get("conceptos", []),
            "enunciado": variante.get("enunciado", ""),
            "codigo_inicial": variante.get(
                "codigo_inicial",
                ejercicio.get("codigo_inicial"),
            ),
            "solucion": (
                variante.get("solucion")
                if data.solucion
                else None
            ),
            "contexto": data.contexto,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error durante la contextualización: {exc}",
        ) from exc
