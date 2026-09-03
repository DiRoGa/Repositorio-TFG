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
    Selecciona uno o varios dominios y conceptos para encontrar
    ejercicios adaptados al nivel deseado.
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
# SELECCIÓN DE DOMINIOS
# =========================================================

st.header("1️⃣ Selecciona los dominios")

dominios_seleccionados = st.multiselect(
    "Dominios disponibles",
    list(CONCEPTOS.keys())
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
    conceptos_disponibles
)


# =========================================================
# DIFICULTAD
# =========================================================

st.header("3️⃣ Selecciona la dificultad")

dificultad = st.radio(
    "Nivel de dificultad",
    [
        "Fácil",
        "Media",
        "Difícil",
        "Muy difícil"
    ],
    horizontal=True
)


# =========================================================
# SOLUCIÓN
# =========================================================

st.header("4️⃣ Opciones")

mostrar_solucion = st.checkbox(
    "Mostrar solución si está disponible"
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

        "dificultad":
            dificultad,

        "solucion":
            mostrar_solucion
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
            resultado[
                "concepto_principal"
            ]
        )


    with col2:

        st.metric(
            "📚 Dominio",
            resultado[
                "dominio"
            ]
        )


    with col3:

        st.metric(
            "📊 Dificultad",
            resultado[
                "dificultad"
            ]
        )


    # -----------------------------------------------------
    # Relevancia
    # -----------------------------------------------------

    if "relevancia" in resultado:

        st.markdown(
            """
            <div title="
            Indica cuántos conceptos del ejercicio
            coinciden con los conceptos seleccionados
            o relacionados mediante el grafo de
            conocimiento.
            "
            style="
                display: inline-block;
                cursor: help;
                margin-top: 10px;
            ">

            🔎 <b>Relevancia</b> ❔

            </div>
            """,

            unsafe_allow_html=True
        )

        st.write(
            f"{resultado['relevancia']} "
            "conceptos coincidentes"
        )


    # -----------------------------------------------------
    # Conceptos utilizados
    # -----------------------------------------------------

    if resultado.get("conceptos"):

        with st.expander(
            "🔗 Conceptos relacionados"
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

        El sistema mantiene los conceptos y la dificultad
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
        y la dificultad originales.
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