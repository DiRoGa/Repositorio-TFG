from graph_extraction import cargar_dataset, obtener_ejercicio

def obtener_ejercicio_json(texto):

    dataset = cargar_dataset()

    resultado = obtener_ejercicio(texto, dataset)

    return resultado