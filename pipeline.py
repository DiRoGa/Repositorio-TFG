from graph_extraction import (
    cargar_dataset,
    obtener_ejercicio
)


# =========================================================
# OBTENER EJERCICIO EN FORMATO JSON
# =========================================================

def obtener_ejercicio_json(
        dominios,
        conceptos,
        solucion=False,
        tipo=None):

    dataset = cargar_dataset()

    return obtener_ejercicio(
        dominios=dominios,
        conceptos=conceptos,
        quiere_solucion=solucion,
        dataset=dataset,
        tipo=tipo
    )


# =========================================================
# PRUEBAS LOCALES
# =========================================================

if __name__ == "__main__":

    dataset = cargar_dataset()

    while True:

        concepto = input(
            "\nConcepto (o salir): "
        )

        if concepto.lower() == "salir":
            break


        # -------------------------------------------------
        # -------------------------------------------------
        # TIPO DE EJERCICIO
        # -------------------------------------------------

        tipo_opcion = input(
            "Tipo [normal/examen/todos]: "
        ).lower()


        if tipo_opcion == "normal":

            tipo = "normal"

        elif tipo_opcion == "examen":

            tipo = "examen"

        elif tipo_opcion == "todos":

            tipo = None

        else:

            print(
                "Tipo no válido. "
                "Se utilizarán todos los tipos."
            )

            tipo = None


        # -------------------------------------------------
        # BUSCAR EJERCICIO
        # -------------------------------------------------

        resultado = obtener_ejercicio(
            dominios=[],
            conceptos=[concepto],
            quiere_solucion=False,
            dataset=dataset,
            tipo=tipo
        )


        # =================================================
        # MOSTRAR RESULTADO
        # =================================================

        if "error" not in resultado:

            print(
                "\n=============================="
            )

            print(
                " EJERCICIO ENCONTRADO"
            )

            print(
                "=============================="
            )


            print(
                f"ID: "
                f"{resultado['id']}"
            )


            print(
                f"Concepto principal: "
                f"{resultado['concepto_principal']}"
            )


            print(
                f"Dominio: "
                f"{resultado['dominio']}"
            )


            print(
                f"Tipo: "
                f"{resultado.get('tipo', 'normal')}"
            )


            print(
                f"Relevancia: "
                f"{resultado['relevancia']}"
            )


            print(
                "\nConceptos relacionados:"
            )

            for c in resultado["conceptos"]:

                print(
                    f" - {c}"
                )


            print(
                "\nEnunciado:"
            )

            print(
                resultado["enunciado"]
            )


            if resultado["codigo_inicial"]:

                print(
                    "\nCódigo inicial:"
                )

                print(
                    resultado["codigo_inicial"]
                )


            if resultado["solucion"]:

                print(
                    "\nSolución:"
                )

                print(
                    resultado["solucion"]
                )


            print(
                "==============================\n"
            )


        else:

            print(
                "\nERROR:"
            )

            print(
                resultado["error"]
            )

            if "sugerencia" in resultado:

                print(
                    f"Sugerencia: "
                    f"{resultado['sugerencia']}"
                )