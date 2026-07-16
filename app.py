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
    conceptos_disponibles.extend(CONCEPTOS[dominio])

conceptos_disponibles = sorted(set(conceptos_disponibles))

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

if st.button("🔍 Buscar ejercicio"):

    if not conceptos_seleccionados:
        st.warning(
            "Debes seleccionar al menos un concepto."
        )
        st.stop()

    payload = {
        "dominios": dominios_seleccionados,
        "conceptos": conceptos_seleccionados,
        "dificultad": dificultad,
        "solucion": mostrar_solucion
    }

    try:

        response = requests.post(
            "http://localhost:8000/ejercicio",
            json=payload
        )

        if response.status_code != 200:
            st.error(
                f"Error en la API ({response.status_code})"
            )
            st.stop()

        resultado = response.json()

        # =====================================================
        # PRESENTACIÓN DEL RESULTADO
        # =====================================================

        st.divider()

        st.subheader(
            f"📘 Ejercicio {resultado['id']}"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "🎯 Concepto principal",
                resultado["concepto_principal"]
            )

        with col2:
            st.metric(
                "📚 Dominio",
                resultado["dominio"]
            )

        with col3:
            st.metric(
                "📊 Dificultad",
                resultado["dificultad"]
            )

        if "relevancia" in resultado:
            st.metric(
                label="🔎 Relevancia",
                value=resultado["relevancia"],
                help="""
            La relevancia representa el número de conceptos del ejercicio
            que coinciden con los conceptos seleccionados por el usuario o
            con conceptos relacionados obtenidos mediante el grafo de conocimiento.

            Una relevancia más alta indica que el ejercicio está más alineado
            con los objetivos de aprendizaje seleccionados.
            """
            )

        st.markdown("## 📝 Enunciado")
        st.write(resultado["enunciado"])

        if resultado.get("codigo_inicial"):
            st.markdown("## 💻 Código inicial")

            st.code(
                resultado["codigo_inicial"],
                language="python"
            )

        if mostrar_solucion and resultado.get("solucion"):

            with st.expander("✅ Mostrar solución"):

                st.code(
                    resultado["solucion"],
                    language="python"
                )

    except requests.exceptions.ConnectionError:

        st.error(
            """
            No se ha podido conectar con la API.

            Comprueba que FastAPI está ejecutándose:

            uvicorn api:app --reload
            """
        )

    except Exception as e:
        st.error(f"Error: {e}")