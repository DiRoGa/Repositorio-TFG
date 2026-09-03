# =========================================================
# CONTEXTUALIZADOR DE EJERCICIOS MEDIANTE IA
# =========================================================

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import json


# =========================================================
# 1. CONFIGURACIÓN DEL MODELO
# =========================================================

llm = ChatOllama(
    model="mistral",
    temperature=0.7
)


# =========================================================
# 2. PROMPT
# =========================================================

prompt_contextualizador = ChatPromptTemplate.from_messages([

    (
        "system",
        """
Eres un asistente especializado en educación y programación.

Tu tarea es contextualizar ejercicios de programación
existentes para proporcionar variedad al estudiante.

IMPORTANTE:

- NO debes cambiar los conceptos de programación que
  trabaja el ejercicio.
- NO debes aumentar la dificultad del ejercicio.
- NO debes introducir conceptos nuevos que no sean
  necesarios para resolverlo.
- Debes mantener la técnica de resolución original.
- Debes mantener el nivel de dificultad indicado.
- Puedes cambiar el contexto narrativo del ejercicio.
- Puedes cambiar nombres de variables, personajes,
  situaciones y datos.
- El resultado debe seguir siendo un ejercicio de
  programación válido.

El ejercicio original debe utilizarse como referencia.

Devuelve ÚNICAMENTE un JSON válido con esta estructura:

{{
    "enunciado": "...",
    "codigo_inicial": "...",
    "solucion": "..."
}}

Si el ejercicio original no tiene código inicial,
devuelve null en "codigo_inicial".

Si no se solicita una solución, devuelve null
en "solucion".
"""
    ),

    (
        "human",
        """
EJERCICIO ORIGINAL:

ID:
{id}

DOMINIO:
{dominio}

CONCEPTOS:
{conceptos}

DIFICULTAD:
{dificultad}

ENUNCIADO:
{enunciado}

CÓDIGO INICIAL:
{codigo_inicial}

SOLUCIÓN ORIGINAL:
{solucion}

SOLICITUD:

Contextualiza este ejercicio para crear una variante
diferente, manteniendo los mismos objetivos pedagógicos.

El nuevo contexto debe ser:

{contexto}

¿Debe incluirse la solución?:
{incluir_solucion}

Devuelve únicamente el JSON solicitado.
"""
    )
])


# =========================================================
# 3. CONTEXTUALIZAR EJERCICIO
# =========================================================

def contextualizar_ejercicio_ia(
        ejercicio,
        contexto,
        incluir_solucion=False):

    """
    Genera una variante contextualizada de un ejercicio.

    El ejercicio original procede del dataset y actúa como
    restricción pedagógica para el LLM.
    """

    codigo_inicial = ejercicio.get(
        "starter_code"
    )

    solucion = ejercicio.get(
        "solution"
    )

    valores = {
        "id": ejercicio.get("id"),
        "dominio": ejercicio.get("domain"),
        "conceptos": ", ".join(
            ejercicio.get("concepts", [])
        ),
        "dificultad": ejercicio.get("difficulty"),
        "enunciado": ejercicio.get("statement"),
        "codigo_inicial":
            codigo_inicial
            if codigo_inicial
            else "No existe código inicial.",
        "solucion":
            solucion
            if incluir_solucion and solucion
            else "No mostrar solución.",
        "contexto": contexto,
        "incluir_solucion":
            "Sí"
            if incluir_solucion
            else "No"
    }

    mensaje = prompt_contextualizador.invoke(
        valores
    )

    respuesta = llm.invoke(
        mensaje
    )

    contenido = respuesta.content

    # =====================================================
    # PARSEO DEL JSON
    # =====================================================

    try:

        resultado = json.loads(
            contenido
        )

    except json.JSONDecodeError:

        # Algunos modelos pueden devolver
        # bloques ```json ... ```

        contenido = contenido.strip()

        if contenido.startswith("```json"):
            contenido = contenido[7:]

        if contenido.endswith("```"):
            contenido = contenido[:-3]

        contenido = contenido.strip()

        try:
            resultado = json.loads(
                contenido
            )

        except json.JSONDecodeError:

            return {
                "error":
                    "El modelo no devolvió un JSON válido.",
                "respuesta_modelo":
                    contenido
            }

    return resultado