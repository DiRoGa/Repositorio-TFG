# =========================================================
# CONTEXTUALIZADOR DE EJERCICIOS MEDIANTE IA
# =========================================================

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import json
import re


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

Tu tarea es contextualizar ejercicios y preguntas de
programación existentes para proporcionar variedad al estudiante.

IMPORTANTE:

- NO debes cambiar los conceptos de programación que
  trabaja el ejercicio.
- NO debes introducir conceptos nuevos que no sean
  necesarios para resolverlo.
- NO debes indicarle al usuario que acceda a APIs, bases
  de datos o elementos externos fuera de su entorno.
- Debes mantener la técnica de resolución original.
- Debes conservar la naturaleza del ejercicio: una pregunta
    teórica debe seguir siendo teórica y una pregunta tipo test
    debe seguir siendo tipo test.
- Si el ejercicio original pide elegir una opción, explicar
    un resultado o analizar un código, NO lo conviertas en un
    programa nuevo ni en un problema práctico complejo.
- En las preguntas tipo test debes mantener el mismo número
    de opciones, una única respuesta correcta y el mismo concepto
    evaluado. Cambia solo el contexto superficial cuando sea
    posible; si no aporta valor, reformula mínimamente la pregunta.
- En las preguntas sobre código debes conservar la operación,
    la estructura y el nivel del código original. Solo puedes
    cambiar nombres, datos o contexto sin alterar lo que se pide
    analizar.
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

TIPO DE EJERCICIO:
{tipo_ejercicio}

FORMATO QUE DEBE CONSERVARSE:
{formato_ejercicio}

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

def detectar_formato_ejercicio(ejercicio):
    """Clasifica el formato para evitar transformar preguntas teóricas en prácticas."""

    enunciado = ejercicio.get(
        "statement",
        ""
    )

    opciones = re.findall(
        r"(?im)^\s*[a-d][).:]\s",
        enunciado
    )

    if opciones or "opciones:" in enunciado.lower():
        return "Pregunta tipo test; conserva las opciones y el mismo número de respuestas."

    enunciado_minusculas = enunciado.lower()

    if any(
            expresion in enunciado_minusculas
            for expresion in (
                "qué hace el siguiente código",
                "qué hace el siguiente programa",
                "qué hace el siguiente",
                "qué salida mostraría",
                "qué salida daría",
                "indica la salida",
                "verdadera o falsa",
                "falsas o verdaderas",
                "selecciona la afirmación",
                "cuál de las siguientes",
                "qué sucede"
            )):
        return "Pregunta teórica o de análisis; conserva la pregunta y exige el mismo tipo de razonamiento."

    if ejercicio.get("starter_code"):
        return "Ejercicio práctico con código inicial; conserva la técnica y la estructura del código."

    return "Ejercicio práctico de programación; conserva el objetivo y el nivel de complejidad."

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

    formato_ejercicio = detectar_formato_ejercicio(
        ejercicio
    )

    valores = {
        "id": ejercicio.get("id"),
        "tipo_ejercicio": ejercicio.get(
            "type",
            ejercicio.get("tipo", "normal")
        ),
        "formato_ejercicio": formato_ejercicio,
        "dominio": ejercicio.get("domain"),
        "conceptos": ", ".join(
            ejercicio.get("concepts", [])
        ),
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