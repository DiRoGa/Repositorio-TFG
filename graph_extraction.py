# =========================================================
# 1. IMPORTS
# =========================================================

import json

from grafo import (
    construir_grafo,
    casos_especiales,
    combinaciones_naturales,
    CONCEPTOS
)


# =========================================================
# 2. CARGA DEL DATASET
# =========================================================

def cargar_dataset(path="exercises_dataset.json"):
    """
    Carga el dataset desde un archivo JSON.

    El dataset original está indexado por ID,
    por lo que se transforma en una lista para
    facilitar las búsquedas.
    """

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return list(data.values())


# =========================================================
# 3. GRAFO Y EXPANSIÓN SEMÁNTICA
# =========================================================

def expandir_concepto(concepto):
    """
    Expande un concepto utilizando el grafo.

    Se añaden:
    - Casos especiales
    - Combinaciones naturales
    - Prerrequisitos

    Esto permite encontrar ejercicios relacionados
    aunque no coincidan exactamente con el concepto
    seleccionado por el usuario.
    """

    relacionados = set([concepto])

    # Casos especiales
    relacionados.update(
        casos_especiales(concepto)
    )

    # Conceptos relacionados frecuentemente
    relacionados.update(
        combinaciones_naturales(concepto)
    )

    # Prerrequisitos
    G_req = construir_grafo(
        ["REQUIERE_PREVIO"]
    )

    if concepto in G_req:
        relacionados.update(
            G_req.successors(concepto)
        )

    return list(relacionados)


# =========================================================
# 4. BÚSQUEDA DE EJERCICIOS
# =========================================================

def buscar_ejercicios(
        conceptos_usuario,
        dataset):
    """
    Busca ejercicios relevantes dentro del dataset.

    Cada ejercicio recibe una puntuación
    en función del número de conceptos
    coincidentes con el conjunto expandido.
    """

    conceptos_relacionados = set()

    for concepto in conceptos_usuario:
        conceptos_relacionados.update(
            expandir_concepto(concepto)
        )

    resultados = []

    for ej in dataset:

        score = sum(
            1
            for c in ej["concepts"]
            if c in conceptos_relacionados
        )

        if score > 0:
            resultados.append(
                (ej, score)
            )

    resultados.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return resultados


# =========================================================
# 5. FILTRADO POR DOMINIO
# =========================================================

def filtrar_por_dominio(
        ejercicios,
        dominios):

    if not dominios:
        return ejercicios

    return [
        (ej, score)
        for ej, score in ejercicios
        if ej["domain"] in dominios
    ]


# =========================================================
# 6. FILTRADO POR DIFICULTAD
# =========================================================

def filtrar_por_dificultad(
        ejercicios,
        dificultad):

    if not dificultad:
        return ejercicios

    return [
        (ej, score)
        for ej, score in ejercicios
        if ej["difficulty"].lower()
        == dificultad.lower()
    ]


# =========================================================
# 7. FORMATEO DE SALIDA
# =========================================================

def formatear_ejercicio(
        ej,
        incluir_solucion=False,
        score=None):
    """
    Devuelve un diccionario estructurado
    para la API y Streamlit.
    """

    return {
        "id": ej["id"],
        "concepto_principal":
            ej["primary_concept"],
        "dominio":
            ej["domain"],
        "dificultad":
            ej["difficulty"],
        "relevancia":
            score,
        "conceptos":
            ej["concepts"],
        "enunciado":
            ej["statement"],
        "codigo_inicial":
            ej["starter_code"],
        "solucion":
            ej["solution"]
            if incluir_solucion
            else None
    }


# =========================================================
# 8. PIPELINE PRINCIPAL
# =========================================================

def obtener_ejercicio(
        dominios,
        conceptos,
        dificultad,
        quiere_solucion,
        dataset):
    """
    Función principal del sistema.

    Flujo:
    1. Expansión semántica mediante el grafo.
    2. Búsqueda por relevancia.
    3. Filtrado por dominio.
    4. Filtrado por dificultad.
    5. Selección del mejor ejercicio.
    """

    if not conceptos:
        return {
            "error":
                "Debe seleccionarse al menos un concepto."
        }

    resultados = buscar_ejercicios(
        conceptos,
        dataset
    )

    print("\n===== RESULTADOS TRAS BÚSQUEDA =====")
    print(f"Total encontrados: {len(resultados)}")

    for ej, score in resultados:
        print(
            ej["id"],
            ej["primary_concept"],
            score
        )

    resultados = filtrar_por_dominio(
        resultados,
        dominios
    )

    resultados = filtrar_por_dificultad(
        resultados,
        dificultad
    )

    if not resultados:
        return {
            "error":
                "No existen ejercicios con esos criterios."
        }

    ejercicio, score = resultados[0]

    return formatear_ejercicio(
        ejercicio,
        incluir_solucion=quiere_solucion,
        score=score
    )


# =========================================================
# 9. MAIN PARA PRUEBAS LOCALES
# =========================================================

if __name__ == "__main__":

    dataset = cargar_dataset()

    resultado = obtener_ejercicio(
        dominios=[
            "Recursividad y algoritmos"
        ],
        conceptos=[
            "Recursividad",
            "Caso base"
        ],
        dificultad="fácil",
        quiere_solucion=False,
        dataset=dataset
    )

    print(
        json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        )
    )