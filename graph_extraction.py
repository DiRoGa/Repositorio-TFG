import json
from pathlib import Path

from grafo import construir_grafo, casos_especiales, combinaciones_naturales, CONCEPTOS


DATASET_PATH = Path(__file__).resolve().parent / "exercises_dataset.json"


def cargar_dataset(path=None):
    """Carga el dataset JSON de ejercicios."""
    ruta = Path(path) if path else DATASET_PATH
    with ruta.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def expandir_concepto(concepto):
    """Amplía un concepto con casos especiales, combinaciones y prerequisitos."""
    expandidos = {concepto}
    expandidos.update(casos_especiales(concepto))
    expandidos.update(combinaciones_naturales(concepto))

    grafo_prerrequisitos = construir_grafo(["REQUIERE_PREVIO"])
    if concepto in grafo_prerrequisitos:
        expandidos.update(grafo_prerrequisitos.successors(concepto))

    return expandidos


def buscar_ejercicios(conceptos_usuario, dataset):
    """Asigna una relevancia según la coincidencia de conceptos."""
    conceptos_expandidos = set()
    for concepto in conceptos_usuario:
        conceptos_expandidos.update(expandir_concepto(concepto))

    resultados = []
    ejercicios = dataset.values() if isinstance(dataset, dict) else dataset

    for ejercicio in ejercicios:
        conceptos_ejercicio = set(ejercicio.get("concepts", []))
        coincidencias = conceptos_ejercicio.intersection(conceptos_expandidos)

        if coincidencias:
            resultados.append((ejercicio, len(coincidencias)))

    resultados.sort(key=lambda elemento: elemento[1], reverse=True)
    return resultados


def filtrar_por_dominio(ejercicios, dominios):
    if not dominios:
        return ejercicios

    dominios = set(dominios)
    return [
        (ejercicio, relevancia)
        for ejercicio, relevancia in ejercicios
        if ejercicio.get("domain") in dominios
    ]


def filtrar_por_tipo(ejercicios, tipo=None):
    if tipo is None:
        return ejercicios

    return [
        (ejercicio, relevancia)
        for ejercicio, relevancia in ejercicios
        if ejercicio.get("type", "normal") == tipo
    ]


def formatear_ejercicio(ejercicio, relevancia, incluir_solucion=False):
    return {
        "id": ejercicio["id"],
        "concepto_principal": ejercicio["primary_concept"],
        "dominio": ejercicio["domain"],
        "tipo": ejercicio.get("type", "normal"),
        "relevancia": relevancia,
        "conceptos": ejercicio.get("concepts", []),
        "enunciado": ejercicio["statement"],
        "codigo_inicial": ejercicio.get("starter_code"),
        "solucion": ejercicio.get("solution") if incluir_solucion else None,
    }


def obtener_ejercicio(
    dominios,
    conceptos,
    quiere_solucion,
    dataset,
    tipo=None,
):
    if not conceptos:
        return {
            "error": "Debes seleccionar al menos un concepto.",
            "sugerencia": "Selecciona uno o varios conceptos para buscar ejercicios.",
        }

    conceptos_validos = {
        concepto
        for lista in CONCEPTOS.values()
        for concepto in lista
    }
    conceptos_desconocidos = [
        concepto for concepto in conceptos
        if concepto not in conceptos_validos
    ]
    if conceptos_desconocidos:
        return {
            "error": "Se han recibido conceptos que no existen en el grafo.",
            "sugerencia": ", ".join(conceptos_desconocidos),
        }

    resultados = buscar_ejercicios(conceptos, dataset)
    resultados = filtrar_por_dominio(resultados, dominios)
    resultados = filtrar_por_tipo(resultados, tipo)

    if not resultados:
        return {
            "error": "No se han encontrado ejercicios que coincidan con la selección.",
            "sugerencia": "Prueba con otros conceptos, temas o tipo de ejercicio.",
        }

    ejercicio, relevancia = resultados[0]
    return formatear_ejercicio(
        ejercicio,
        relevancia,
        incluir_solucion=quiere_solucion,
    )
