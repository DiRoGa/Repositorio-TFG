import json
import re

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate


llm = ChatOllama(
    model="mistral",
    temperature=0.7,
)

prompt_contextualizador = ChatPromptTemplate.from_messages([
    (
        "system",
        """
Eres un asistente especializado en educación y programación.
Tu tarea es contextualizar un ejercicio de programación existente.

Debes cumplir estas reglas:
- Conserva todos los conceptos de programación que trabaja el ejercicio.
- No introduzcas conceptos nuevos que sean necesarios para resolverlo.
- Conserva el objetivo pedagógico y la técnica de resolución original.
- No cambies la naturaleza ni los requisitos esenciales del ejercicio.
- Puedes cambiar el contexto narrativo, los nombres, las situaciones y los datos.
- El enunciado resultante debe ser claro, coherente y estar en español.
- Si se proporciona código inicial, adáptalo únicamente cuando sea necesario
  para que encaje con el nuevo contexto, sin cambiar su propósito.
- Si se solicita solución, adapta la solución manteniendo la lógica y los
  conceptos originales. Si no se solicita, devuelve null en solucion.

Devuelve exclusivamente un objeto JSON válido con estas claves:
{{
  "enunciado": "enunciado contextualizado",
  "codigo_inicial": "código adaptado o null",
  "solucion": "solución adaptada o null"
}}
No incluyas explicaciones fuera del JSON.
        """,
    ),
    (
        "human",
        """
EJERCICIO ORIGINAL

ID: {id}
DOMINIO: {dominio}
CONCEPTOS: {conceptos}
ENUNCIADO: {enunciado}
CÓDIGO INICIAL: {codigo_inicial}
SOLUCIÓN ORIGINAL: {solucion}

CONTEXTO SOLICITADO: {contexto}
¿DEBES INCLUIR SOLUCIÓN?: {incluir_solucion}
        """,
    ),
])


def _extraer_json(texto):
    texto = texto.strip()
    texto = re.sub(r"^```(?:json)?\s*", "", texto)
    texto = re.sub(r"\s*```$", "", texto)

    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        inicio = texto.find("{")
        fin = texto.rfind("}")
        if inicio == -1 or fin == -1 or fin <= inicio:
            raise
        return json.loads(texto[inicio:fin + 1])


def contextualizar_ejercicio_ia(ejercicio, contexto, incluir_solucion=False):
    """Genera una variante contextualizada del ejercicio recibido."""
    valores = {
        "id": ejercicio.get("id", ""),
        "dominio": ejercicio.get("dominio", ""),
        "conceptos": ", ".join(ejercicio.get("conceptos", [])),
        "enunciado": ejercicio.get("enunciado", ""),
        "codigo_inicial": (
            ejercicio.get("codigo_inicial")
            or "No existe código inicial."
        ),
        "solucion": (
            ejercicio.get("solucion")
            if incluir_solucion and ejercicio.get("solucion")
            else "No mostrar solución."
        ),
        "contexto": contexto,
        "incluir_solucion": "Sí" if incluir_solucion else "No",
    }

    try:
        respuesta = llm.invoke(prompt_contextualizador.format_messages(**valores))
        resultado = _extraer_json(respuesta.content)

        if not isinstance(resultado, dict) or not resultado.get("enunciado"):
            return {"error": "El modelo no ha generado un enunciado válido."}

        if not incluir_solucion:
            resultado["solucion"] = None

        if "codigo_inicial" not in resultado:
            resultado["codigo_inicial"] = ejercicio.get("codigo_inicial")

        return resultado

    except Exception as exc:
        return {"error": f"No se ha podido contextualizar el ejercicio: {exc}"}
