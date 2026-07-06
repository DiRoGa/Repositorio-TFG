from graph_extraction import cargar_dataset, obtener_ejercicio

def obtener_ejercicio_json(texto):
    dataset = cargar_dataset()
    return obtener_ejercicio(texto, dataset)


if __name__ == "__main__":
    resultado = obtener_ejercicio_json(
        "Quiero un ejercicio de listas"
    )

    print(resultado)