# =========================================================
# 1. IMPORTS
# =========================================================

import json

from grafo import (
    construir_grafo,
    casos_especiales,
    combinaciones_naturales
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
    - El propio concepto.
    - Casos especiales.
    - Combinaciones naturales.
    - Prerrequisitos.

    Esto permite encontrar ejercicios relacionados
    aunque no coincidan exactamente con el concepto
    seleccionado por el usuario.
    """

    relacionados = {concepto}

    # Casos especiales
    relacionados.update(
        casos_especiales(concepto)
    )

    # Combinaciones naturales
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

    Cada ejercicio recibe una puntuación en función
    del número de conceptos coincidentes con el
    conjunto de conceptos relacionados obtenido
    mediante el grafo.

    La puntuación NO representa una probabilidad,
    sino el número de conceptos coincidentes.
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
            for concepto in ej["concepts"]
            if concepto in conceptos_relacionados
        )

        if score > 0:
            resultados.append(
                (ej, score)
            )

    # Los ejercicios con mayor número de
    # coincidencias aparecen primero.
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
    """
    Filtra los ejercicios según los dominios
    seleccionados por el usuario.

    Si no se especifican dominios, no se aplica
    ningún filtro.
    """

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
    """
    Filtra los ejercicios según su dificultad.

    Si no se especifica una dificultad, no se aplica
    ningún filtro.
    """

    if not dificultad:
        return ejercicios

    return [
        (ej, score)
        for ej, score in ejercicios
        if ej["difficulty"].lower()
        == dificultad.lower()
    ]


# =========================================================
# 7. FILTRADO POR TIPO
# =========================================================

def filtrar_por_tipo(
        ejercicios,
        tipo=None):
    """
    Filtra los ejercicios según su tipo.

    El campo 'type' permite diferenciar, por ejemplo,
    los ejercicios normales de los ejercicios de examen.

    Los ejercicios antiguos que no tengan el campo
    'type' se consideran ejercicios normales.

    Si no se especifica un tipo, no se aplica ningún filtro.
    """

    if not tipo:
        return ejercicios

    return [
        (ej, score)
        for ej, score in ejercicios
        if ej.get("type", "normal").lower()
        == tipo.lower()
    ]


# =========================================================
# 8. FORMATEO DE SALIDA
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
        "id":
            ej["id"],

        "concepto_principal":
            ej["primary_concept"],

        "dominio":
            ej["domain"],

        "dificultad":
            ej["difficulty"],

        "tipo":
            ej.get("type", "normal"),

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
# 9. PIPELINE PRINCIPAL
# =========================================================

def obtener_ejercicio(
        dominios,
        conceptos,
        dificultad,
        quiere_solucion,
        dataset,
        tipo=None):
    """
    Función principal del sistema.

    Flujo:

    1. Expansión semántica mediante el grafo.
    2. Búsqueda por relevancia.
    3. Filtrado por dominio.
    4. Filtrado por dificultad.
    5. Filtrado opcional por tipo.
    6. Selección del ejercicio más relevante.

    El parámetro 'tipo' permite solicitar,
    por ejemplo, únicamente ejercicios de examen.
    """

    # -----------------------------------------------------
    # Comprobación de conceptos
    # -----------------------------------------------------

    if not conceptos:
        return {
            "error":
                "Debe seleccionarse al menos un concepto."
        }

    # -----------------------------------------------------
    # 1. Búsqueda semántica
    # -----------------------------------------------------

    resultados = buscar_ejercicios(
        conceptos,
        dataset
    )

    if not resultados:
        return {
            "error": (
                "No existen ejercicios relacionados "
                "con los conceptos seleccionados."
            )
        }

    # -----------------------------------------------------
    # 2. Filtrado por dominio
    # -----------------------------------------------------

    resultados_dominio = filtrar_por_dominio(
        resultados,
        dominios
    )

    if not resultados_dominio:
        return {
            "error": (
                "Se encontraron ejercicios relacionados "
                "con los conceptos seleccionados, pero "
                "ninguno pertenece a los dominios elegidos."
            )
        }

    # -----------------------------------------------------
    # 3. Filtrado por dificultad
    # -----------------------------------------------------

    resultados_dificultad = filtrar_por_dificultad(
        resultados_dominio,
        dificultad
    )

    if not resultados_dificultad:
        return {
            "error": (
                f"No existen ejercicios de dificultad "
                f"'{dificultad}' para los conceptos "
                "seleccionados."
            ),
            "sugerencia": (
                "Prueba con otra dificultad o amplía "
                "los conceptos."
            )
        }

    # -----------------------------------------------------
    # 4. Filtrado por tipo
    # -----------------------------------------------------

    resultados_tipo = filtrar_por_tipo(
        resultados_dificultad,
        tipo
    )

    if not resultados_tipo:
        return {
            "error": (
                f"No existen ejercicios de tipo "
                f"'{tipo}' que cumplan los criterios "
                "seleccionados."
            ),
            "sugerencia": (
                "Prueba con otros conceptos, "
                "dominios o criterios de búsqueda."
            )
        }

    # -----------------------------------------------------
    # 5. Selección del ejercicio
    # -----------------------------------------------------

    ejercicio, score = resultados_tipo[0]

    return formatear_ejercicio(
        ejercicio,
        incluir_solucion=quiere_solucion,
        score=score
    )


# =========================================================
# 10. MAIN PARA PRUEBAS LOCALES
# =========================================================

if __name__ == "__main__":

    dataset = cargar_dataset()

    resultado = obtener_ejercicio (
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