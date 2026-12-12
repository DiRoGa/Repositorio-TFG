from graph_extraction import cargar_dataset, obtener_ejercicio


def obtener_ejercicio_json(
    dominios,
    conceptos,
    solucion=False,
    tipo=None,
):
    """
    Carga el dataset y devuelve un ejercicio con el formato
    que utiliza la interfaz de Streamlit.
    """
    dataset = cargar_dataset()

    return obtener_ejercicio(
        dominios=dominios,
        conceptos=conceptos,
        quiere_solucion=solucion,
        dataset=dataset,
        tipo=tipo,
    )
