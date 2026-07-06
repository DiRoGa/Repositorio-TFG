from graph_extraction import cargar_dataset, obtener_ejercicio

def obtener_ejercicio_json(texto):
    dataset = cargar_dataset()
    return obtener_ejercicio(texto, dataset)


if __name__ == "__main__":

    dataset = cargar_dataset()

    while True:

        consulta = input("\n¿Qué ejercicio quieres? (o 'salir'): ")

        if consulta.lower() == "salir":
            break

        resultado = obtener_ejercicio(consulta, dataset)

        if isinstance(resultado, dict):

            print("\n==============================")
            print(" EJERCICIO ENCONTRADO")
            print("==============================")

            print(f"ID: {resultado['id']}")
            print(f"Concepto: {resultado['concepto_principal']}")
            print(f"Dominio: {resultado['dominio']}")
            print(f"Dificultad: {resultado['dificultad']}")
            print(f"Relevancia: {resultado['relevancia']}")

            print("\nConceptos relacionados:")
            for c in resultado["conceptos"]:
                print(f" - {c}")

            print("\nEnunciado:")
            print(resultado["enunciado"])

            if resultado["codigo_inicial"]:
                print("\nCódigo inicial:")
                print(resultado["codigo_inicial"])

            if resultado["solucion"]:
                print("\nSolución:")
                print(resultado["solucion"])

            print("==============================\n")

        else:
            print(resultado)