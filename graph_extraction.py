# =========================================================
# 1. IMPORTS
# =========================================================

# Librería para trabajar con grafos (estructura de conocimiento)
import networkx as nx

# Librerías de LangChain para trabajar con prompts y LLMs
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from grafo import construir_grafo, casos_especiales, combinaciones_naturales, CONCEPTOS

# Librería para manejar JSON (dataset + parsing del LLM)
import json


# =========================================================
# 2. CONFIGURACIÓN DEL MODELO (LLM)
# =========================================================

# Inicializamos el modelo local mediante Ollama
# 'mistral' es un modelo eficiente para tareas de clasificación
llm = ChatOllama(model="mistral", temperature=0)

# Prompt que obliga al modelo a devolver un JSON estructurado
# Esto permite convertir lenguaje natural en datos utilizables
prompt_parser = ChatPromptTemplate.from_messages([
    ("system",
     "Eres un sistema que extrae información estructurada.\n"
     "Debes devolver un JSON con:\n"
     "- concepto (uno de la lista)\n"
     "- dificultad (Fácil, Media, Difícil, Muy difícil)\n"
     "- solucion (true/false)\n"
     "Responde SOLO con JSON válido.\n"
     
     "Reglas\n:"
     "- concepto: obligatorio\n"
     "- dificultad: solo si el usuario la indica explícitamente\n"
     "- solucion: true solo si el usuario pide la solución\n"

     "Si no se menciona dificultad devuelve null.\n"
     "Si no se menciona solución devuelve false\n"),

    ("human",
     "Lista de conceptos:\n{conceptos}\n\n"
     "Petición:\n{input}\n\n"
     "JSON:")
])


# =========================================================
# 3. CARGA DEL DATASET
# =========================================================

def cargar_dataset(path="exercises_dataset.json"):
    """
    Carga el dataset desde un archivo JSON.

    El dataset original es un diccionario indexado por ID,
    pero se transforma en lista para facilitar iteraciones.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return list(data.values())


# =========================================================
# 4. NORMALIZACIÓN DE DATOS
# =========================================================

def normalizar_dificultad(dificultad):
    """
    Convierte diferentes formas de escribir la dificultad
    a un formato estándar.

    Ejemplo:
    'fácil' → 'Facil'
    """
    d = dificultad.lower()

    if "fácil" in d:
        return "Fácil"
    elif "media" in d:
        return "Media"
    elif "difícil" in d:
        return "Difícil"
    elif "muy" in d:
        return "Muy difícil"
    else:
        return "Fácil"


def normalizar_concepto(concepto):
    """
    Ajusta el concepto devuelto por el LLM al formato
    exacto usado en el grafo/dataset.
    """
    concepto_lower = concepto.lower()

    for dominio in CONCEPTOS.values():
        for c in dominio:
            if concepto_lower in c.lower():
                return c

    return None


# =========================================================
# 5. PARSEO DEL INPUT (LLM)
# =========================================================

def parsear_input(input_usuario):
    """
    Usa el LLM para transformar lenguaje natural
    en un JSON estructurado con:
    - concepto
    - dificultad
    - si quiere solución
    """
    response = llm.invoke(
        prompt_parser.format_messages(
            conceptos=", ".join([c for d in CONCEPTOS.values() for c in d]),
            input=input_usuario
        )
    )

    try:
        data = json.loads(response.content)

        dificultad = data.get("dificultad")

        if dificultad:
            dificultad = normalizar_dificultad(dificultad)

        return {
            "concepto": data.get("concepto"),
            "dificultad": dificultad,
            "solucion": data.get("solucion", False)
        }

    except:
        print("[ERROR] JSON inválido:", response.content)
        return None


# =========================================================
# 6. GRAFO Y EXPANSIÓN SEMÁNTICA
# =========================================================

from grafo import construir_grafo, casos_especiales, combinaciones_naturales

def expandir_concepto(concepto):
    """
    Amplía el concepto original utilizando el grafo.

    Se añaden:
    - Casos especiales (más concretos)
    - Combinaciones naturales
    - Prerequisitos

    Esto permite pasar de una búsqueda simple a una
    búsqueda semántica basada en contexto.
    """
    relacionados = set([concepto])

    # Casos más específicos
    relacionados.update(casos_especiales(concepto))

    # Conceptos que suelen aparecer juntos
    relacionados.update(combinaciones_naturales(concepto))

    # Prerequisitos
    G_req = construir_grafo(["REQUIERE_PREVIO"])
    if concepto in G_req:
        relacionados.update(G_req.successors(concepto))

    return list(relacionados)


# =========================================================
# 7. BÚSQUEDA DE EJERCICIOS
# =========================================================

def buscar_ejercicios(concepto, dataset):
    """
    Busca ejercicios relevantes en el dataset.

    Se calcula un score basado en cuántos conceptos
    coinciden con el conjunto expandido.
    """
    conceptos_relacionados = expandir_concepto(concepto)

    resultados = []

    for ej in dataset:
        score = sum(
            1 for c in ej["concepts"]
            if c in conceptos_relacionados
        )

        if score > 0:
            resultados.append((ej, score))

    # Ordenamos por relevancia
    resultados.sort(key=lambda x: x[1], reverse=True)

    return resultados


# =========================================================
# 8. FILTRADO POR DIFICULTAD
# =========================================================

def filtrar_por_dificultad(ejercicios, dificultad):
    """
    Filtra los ejercicios para que coincidan con el
    nivel de dificultad solicitado por el usuario.
    """
    dificultad = normalizar_dificultad(dificultad)

    return [
        (ej, score)
        for ej, score in ejercicios
        if normalizar_dificultad(ej["difficulty"]) == dificultad
    ]


# =========================================================
# 9. FORMATEO DE SALIDA
# =========================================================

def formatear_ejercicio(ej, incluir_solucion=False, score=None):
    """
    Prepara el ejercicio para mostrarlo al usuario
    de forma clara y legible.
    """
    salida = f"\n📘 {ej['id']} - {ej['primary_concept']}\n"
    salida += f"\n📊 Dificultad: {ej['difficulty']}\n\n"

    if score is not None:
        salida += f"\n🔎 Relevancia: {score}\n"

    salida += f"\n{ej['statement']}\n"

    if ej["starter_code"]:
        salida += "\n💻 Código inicial:\n"
        salida += ej["starter_code"]

    if incluir_solucion:
        salida += "\n\n✅ Solución:\n"
        salida += ej.get("solution", "No disponible")

    return salida


# =========================================================
# 10. PIPELINE PRINCIPAL
# =========================================================

def obtener_ejercicio(input_usuario, dataset):
    """
    Función principal que coordina todo el sistema:

    1. Interpreta la petición (LLM)
    2. Normaliza los datos
    3. Busca ejercicios relevantes
    4. Filtra por dificultad
    5. Devuelve el mejor resultado
    """
    data = parsear_input(input_usuario)

    if not data:
        return "Error interpretando la petición"

    concepto = normalizar_concepto(data["concepto"])
    dificultad = data["dificultad"]
    quiere_solucion = data["solucion"]

    print(f"[DEBUG] Concepto: {concepto}")
    print(f"[DEBUG] Dificultad: {dificultad}")
    print(f"[DEBUG] Solución: {quiere_solucion}")

    if not concepto:
        return "Concepto no válido"

    # Búsqueda semántica
    resultados = buscar_ejercicios(concepto, dataset)

    # Filtrado por nivel
    if dificultad:
        resultados = filtrar_por_dificultad(resultados, dificultad)

    if not resultados:
        return "No hay ejercicios con esos criterios"

    ejercicio, score = resultados[0]

    return formatear_ejercicio(ejercicio, quiere_solucion, score)


# =========================================================
# 11. MAIN (EJECUCIÓN)
# =========================================================

if __name__ == "__main__":
    dataset = cargar_dataset()

    while True:
        consulta = input("\n¿Qué ejercicio quieres? (o 'salir'): ")

        if consulta.lower() == "salir":
            break

        resultado = obtener_ejercicio(consulta, dataset)

        print(resultado)