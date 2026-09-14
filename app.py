import streamlit as st
import requests

from grafo import CONCEPTOS


# =========================================================
# CONFIGURACIÓN DE LA PÁGINA
# =========================================================

st.set_page_config(
    page_title="Asistente Inteligente de Ejercicios",
    page_icon="📘",
    layout="wide"
)

st.title("📘 Asistente Inteligente de Ejercicios")

st.write(
    """
    Selecciona uno o varios temas y conceptos para encontrar
    ejercicios adaptados a tus necesidades.
    """
)


# =========================================================
# SESSION STATE
# =========================================================

# Ejercicio encontrado por el sistema
if "resultado" not in st.session_state:
    st.session_state.resultado = None

# Variante contextualizada por la IA
if "variante" not in st.session_state:
    st.session_state.variante = None


# =========================================================
# SELECCIÓN DE TEMAS
# =========================================================

st.header("1️⃣ Selecciona los temas")

dominios_seleccionados = st.multiselect(
    "Temas disponibles",
    list(CONCEPTOS.keys()),
    help=(
        "Un tema corresponde a un area de programación, "
        "que ha sido impartido en clase."
    )
)


# =========================================================
# SELECCIÓN DE CONCEPTOS
# =========================================================

conceptos_disponibles = []

for dominio in dominios_seleccionados:

    conceptos_disponibles.extend(
        CONCEPTOS[dominio]
    )

conceptos_disponibles = sorted(
    set(conceptos_disponibles)
)


st.header("2️⃣ Selecciona los conceptos")

conceptos_seleccionados = st.multiselect(
    "Conceptos disponibles",
    conceptos_disponibles,
    help=(
        "Los conceptos son ideas concretas que trabaja un "
        "ejercicio dentro de los temas seleccionados."
    )
)


# =========================================================
# TIPO DE EJERCICIO
# =========================================================

st.header("3️⃣ Tipo de ejercicio")

tipo_seleccionado = st.radio(
    "¿Qué tipo de ejercicio quieres realizar?",
    [
        "Práctica",
        "Examen",
        "Todos"
    ],
    horizontal=True,
    help=(
        "'Práctica' corresponde a ejercicios habituales impartidos en el aula; 'Examen' "
        "corresponde a ejercicios obtenidos de pruebas prácticas/teóricas anteriores."
    )
)

# Convertimos la opción de la interfaz al valor
# utilizado internamente por el sistema.
if tipo_seleccionado == "Práctica":
    tipo = "normal"

elif tipo_seleccionado == "Examen":
    tipo = "examen"

else:
    tipo = None


# =========================================================
# SOLUCIÓN
# =========================================================

st.header("4️⃣ Opciones")

mostrar_solucion = st.checkbox(
    "Mostrar solución si está disponible",
    help=(
        "Incluye la solución del ejercicio si se "
        "dispone de ella."
    )
)


# =========================================================
# BOTÓN DE BÚSQUEDA
# =========================================================

if st.button(
    "🔍 Buscar ejercicio",
    use_container_width=True
):

    # -----------------------------------------------------
    # Comprobación de conceptos
    # -----------------------------------------------------

    if not conceptos_seleccionados:

        st.warning(
            "Debes seleccionar al menos un concepto."
        )

        st.stop()


    # -----------------------------------------------------
    # Datos enviados a la API
    # -----------------------------------------------------

    payload = {

        "dominios":
            dominios_seleccionados,

        "conceptos":
            conceptos_seleccionados,

        "solucion":
            mostrar_solucion,

        "tipo":
            tipo
    }


    try:

        response = requests.post(

            "http://localhost:8000/ejercicio",

            json=payload
        )


        # -------------------------------------------------
        # Comprobar respuesta
        # -------------------------------------------------

        if response.status_code != 200:

            st.error(
                f"Error en la API "
                f"({response.status_code})"
            )

            st.stop()


        resultado = response.json()


        # =================================================
        # COMPROBAR ERRORES
        # =================================================

        if "error" in resultado:

            st.error(
                resultado["error"]
            )

            if "sugerencia" in resultado:

                st.info(
                    f"💡 {resultado['sugerencia']}"
                )

            # Eliminamos resultados anteriores
            st.session_state.resultado = None
            st.session_state.variante = None

            st.stop()


        # =================================================
        # GUARDAR EJERCICIO EN SESSION STATE
        # =================================================

        st.session_state.resultado = resultado

        # Cada nueva búsqueda elimina la variante anterior
        st.session_state.variante = None


    except requests.exceptions.ConnectionError:

        st.error(
            """
            No se ha podido conectar con la API.

            Comprueba que FastAPI está ejecutándose:

            uvicorn api:app --reload
            """
        )

        st.stop()


    except Exception as e:

        st.error(
            f"Error inesperado: {e}"
        )

        st.stop()


# =========================================================
# MOSTRAR EJERCICIO
# =========================================================

if st.session_state.resultado:

    resultado = st.session_state.resultado


    # =====================================================
    # PRESENTACIÓN DEL EJERCICIO ORIGINAL
    # =====================================================

    st.divider()

    st.subheader(
        f"📘 Ejercicio {resultado['id']}"
    )


    # -----------------------------------------------------
    # Información del ejercicio
    # -----------------------------------------------------

    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "🎯 Concepto principal",
            resultado["concepto_principal"],
            help=(
                "Es el concepto que representa el objetivo "
                "principal del ejercicio."
            )
        )


    with col2:

        st.metric(
            "📚 Tema",
            resultado["dominio"],
            help=(
                "Es el área general de programación a la que "
                "pertenece el ejercicio."
            )
        )


    with col3:

        tipo_mostrar = resultado.get(
            "tipo",
            "normal"
        )

        if tipo_mostrar == "examen":
            tipo_mostrar = "Examen"
        else:
            tipo_mostrar = "Práctica"

        st.metric(
            "📝 Tipo",
            tipo_mostrar,
            help=(
                "Indica si el ejercicio está pensado para "
                "práctica o para examen."
            )
        )


    # -----------------------------------------------------
    # Relevancia
    # -----------------------------------------------------

    if "relevancia" in resultado:

        st.metric(
            "🔎 Relevancia",
            f"{resultado['relevancia']} conceptos",
            help=(
                "Indica cuántos conceptos del ejercicio "
                "coinciden con los seleccionados o están "
                "relacionados entre ellos."
            )
        )


    # -----------------------------------------------------
    # Conceptos utilizados
    # -----------------------------------------------------

    if resultado.get("conceptos"):

        with st.expander(
            "🔗 Conceptos relacionados",
            expanded=False
        ):

            for concepto in resultado[
                "conceptos"
            ]:

                st.write(
                    f"• {concepto}"
                )


    # -----------------------------------------------------
    # Enunciado
    # -----------------------------------------------------

    st.markdown(
        "## 📝 Enunciado"
    )

    st.write(
        resultado[
            "enunciado"
        ]
    )


    # -----------------------------------------------------
    # Código inicial
    # -----------------------------------------------------

    if resultado.get(
        "codigo_inicial"
    ):

        st.markdown(
            "## 💻 Código inicial"
        )

        st.code(
            resultado[
                "codigo_inicial"
            ],
            language="python"
        )


    # -----------------------------------------------------
    # Solución
    # -----------------------------------------------------

    if (
        mostrar_solucion
        and resultado.get(
            "solucion"
        )
    ):

        with st.expander(
            "✅ Mostrar solución"
        ):

            st.code(
                resultado[
                    "solucion"
                ],
                language="python"
            )


    # =====================================================
    # CONTEXTUALIZADOR
    # =====================================================

    st.divider()

    st.subheader(
        "✨ Variante contextualizada mediante IA"
    )

    st.write(
        """
        Puedes generar una variante del ejercicio
        utilizando inteligencia artificial.

        El sistema mantiene los conceptos
        del ejercicio original, pero adapta su contexto
        para proporcionar una situación diferente.
        """
    )


    # =====================================================
    # CONTEXTOS PREDEFINIDOS
    # =====================================================

    contextos = [

        "Videojuegos",

        "Música",

        "Deportes",

        "Astronomía",

        "Ciencia",

        "Cocina",

        "Medio ambiente",

        "Redes sociales",

        "Vida cotidiana",

        "Educación",

        "Personalizado"
    ]


    contexto_seleccionado = st.selectbox(

        "Selecciona un contexto",

        contextos
    )


    # =====================================================
    # CONTEXTO PERSONALIZADO
    # =====================================================

    if contexto_seleccionado == "Personalizado":

        contexto_personalizado = st.text_input(

            "Especifica el contexto",

            placeholder=(
                "Ej.: videojuegos de estrategia, "
                "exploración espacial, gestión de una "
                "biblioteca..."
            )
        )

        contexto_final = contexto_personalizado

    else:

        contexto_final = contexto_seleccionado


    # =====================================================
    # INFORMACIÓN
    # =====================================================

    st.info(
        """
        💡 **¿Cómo funciona?**

        El ejercicio original se selecciona utilizando
        el grafo de conocimiento y el dataset.

        Posteriormente, el modelo de IA genera una variante
        contextualizada intentando mantener los conceptos
        originales.
        """
    )


    # =====================================================
    # BOTÓN DE GENERACIÓN
    # =====================================================

    if st.button(
        "✨ Generar variante con IA",
        use_container_width=True
    ):

        # -------------------------------------------------
        # Comprobar contexto
        # -------------------------------------------------

        if not contexto_final.strip():

            st.warning(
                "Debes especificar un contexto."
            )

            st.stop()


        # -------------------------------------------------
        # Payload
        # -------------------------------------------------

        payload_contextualizacion = {

            "ejercicio":
                st.session_state.resultado,

            "contexto":
                contexto_final,

            "solucion":
                mostrar_solucion
        }


        # -------------------------------------------------
        # Llamada a la API
        # -------------------------------------------------

        with st.spinner(
            "🤖 Generando variante mediante IA..."
        ):

            try:

                response_ia = requests.post(

                    "http://localhost:8000/"
                    "ejercicio/contextualizar",

                    json=payload_contextualizacion
                )


                # -----------------------------------------
                # Comprobar respuesta
                # -----------------------------------------

                if response_ia.status_code != 200:

                    st.error(
                        "Error al generar la variante "
                        f"({response_ia.status_code})"
                    )

                    st.stop()


                variante = response_ia.json()


                # -----------------------------------------
                # Comprobar error del contextualizador
                # -----------------------------------------

                if "error" in variante:

                    st.error(
                        variante["error"]
                    )

                    st.session_state.variante = None

                    st.stop()


                # -----------------------------------------
                # Guardar variante
                # -----------------------------------------

                st.session_state.variante = variante


            except requests.exceptions.ConnectionError:

                st.error(
                    """
                    No se ha podido conectar con la API.

                    Comprueba que FastAPI está ejecutándose:

                    uvicorn api:app --reload
                    """
                )

                st.stop()


            except Exception as e:

                st.error(
                    f"Error inesperado: {e}"
                )

                st.stop()


# =========================================================
# MOSTRAR VARIANTE CONTEXTUALIZADA
# =========================================================

if st.session_state.variante:

    variante = st.session_state.variante

    st.divider()

    st.subheader(
        "✨ Variante contextualizada mediante IA"
    )


    # =====================================================
    # CONTEXTO
    # =====================================================

    st.markdown("### 🌎 Contexto")

    st.info(
        variante.get(
            "contexto",
            "Contexto personalizado"
        )
    )


    # =====================================================
    # ENUNCIADO GENERADO
    # =====================================================

    st.markdown("### 📝 Nuevo enunciado")

    st.write(
        variante["enunciado"]
    )


    # =====================================================
    # CÓDIGO INICIAL
    # =====================================================

    if variante.get("codigo_inicial"):

        st.markdown(
            "### 💻 Código inicial"
        )

        st.code(
            variante["codigo_inicial"],
            language="python"
        )


    # =====================================================
    # SOLUCIÓN
    # =====================================================

    if (
        mostrar_solucion
        and variante.get("solucion")
    ):

        with st.expander(
            "✅ Mostrar solución"
        ):

            st.code(
                variante["solucion"],
                language="python"
            )


    # =====================================================
    # EJERCICIO ORIGINAL
    # =====================================================

    ejercicio_original = (
        st.session_state.resultado
    )

    with st.expander(
        "ℹ️ Ejercicio en el que se basa"
    ):

        st.write(
            f"**ID:** {ejercicio_original['id']}"
        )

        st.markdown(
            "**Enunciado original:**"
        )

        st.write(
            ejercicio_original["enunciado"]
        )