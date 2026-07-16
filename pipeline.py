from graph_extraction import (
    cargar_dataset,
    obtener_ejercicio
)


def obtener_ejercicio_json(
        dominios,
        conceptos,
        dificultad,
        solucion=False):

    dataset = cargar_dataset()

    return obtener_ejercicio(
        dominios=dominios,
        conceptos=conceptos,
        dificultad=dificultad,
        quiere_solucion=solucion,
        dataset=dataset
    )


if __name__ == "__main__":

    dataset = cargar_dataset()

    while True:

        concepto = input("\nConcepto (o salir): ")

        if concepto.lower() == "salir":
            break

        dificultad = input(
            "Dificultad [Fácil/Media/Difícil/Muy difícil]: "
        )

        resultado = obtener_ejercicio(
            dominios=[],
            conceptos=[concepto],
            dificultad=dificultad,
            quiere_solucion=False,
            dataset=dataset
        )

        if isinstance(resultado, dict):

            print("\n==============================")
            print(" EJERCICIO ENCONTRADO")
            print("==============================")

            print(f"ID: {resultado['id']}")
            print(
                f"Concepto principal: "
                f"{resultado['concepto_principal']}"
            )
            print(
                f"Dominio: "
                f"{resultado['dominio']}"
            )
            print(
                f"Dificultad: "
                f"{resultado['dificultad']}"
            )
            print(
                f"Relevancia: "
                f"{resultado['relevancia']}"
            )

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