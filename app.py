import os
import requests
import streamlit as st

from grafo import CONCEPTOS
from pipeline import obtener_ejercicio_json


# =========================================================
# CONFIGURACIÓN
# =========================================================

st.set_page_config(
    page_title="Asistente Inteligente de Ejercicios",
    page_icon="📘",
    layout="wide",
)

API_URL = (
    st.secrets.get("API_URL", "")
    if hasattr(st, "secrets")
    else ""
) or os.getenv("API_URL", "")
API_URL = API_URL.rstrip("/")

REQUEST_TIMEOUT = 180

st.title("📘 Asistente Inteligente de Ejercicios")
st.write(
    "Selecciona uno o varios temas y conceptos para encontrar "
    "ejercicios adaptados a tus necesidades."
)

if "resultado" not in st.session_state:
    st.session_state.resultado = None
if "variante" not in st.session_state:
    st.session_state.variante = None


# =========================================================
# SELECCIÓN DE TEMAS Y CONCEPTOS
# =========================================================

st.header("1️⃣ Selecciona los temas")
dominios_seleccionados = st.multiselect(
    "Temas disponibles",
    list(CONCEPTOS.keys()),
    help="Un tema corresponde a un área de programación impartida en clase.",
)

conceptos_disponibles = sorted({
    concepto
    for dominio in dominios_seleccionados
    for concepto in CONCEPTOS[dominio]
})

st.header("2️⃣ Selecciona los conceptos")
conceptos_seleccionados = st.multiselect(
    "Conceptos disponibles",
    conceptos_disponibles,
    help="Selecciona los conceptos que quieres practicar.",
)

st.header("3️⃣ Tipo de ejercicio")
tipo_seleccionado = st.radio(
    "¿Qué tipo de ejercicio quieres realizar?",
    ["Práctica", "Examen", "Todos"],
    horizontal=True,
    help=(
        "'Práctica' corresponde a ejercicios habituales de clase; "
        "'Examen' corresponde a ejercicios procedentes de pruebas anteriores."
    ),
)
tipo = {
    "Práctica": "normal",
    "Examen": "examen",
    "Todos": None,
}[tipo_seleccionado]

st.header("4️⃣ Opciones")
mostrar_solucion = st.checkbox("Mostrar solución si está disponible")


# =========================================================
# BÚSQUEDA LOCAL (NO REQUIERE LA API NI LA VPN)
# =========================================================

if st.button("🔍 Buscar ejercicio", use_container_width=True):
    if not conceptos_seleccionados:
        st.warning("Debes seleccionar al menos un concepto.")
    else:
        try:
            with st.spinner("Buscando un ejercicio en el dataset..."):
                resultado = obtener_ejercicio_json(
                    dominios=dominios_seleccionados,
                    conceptos=conceptos_seleccionados,
                    solucion=mostrar_solucion,
                    tipo=tipo,
                )

            if isinstance(resultado, dict) and "error" in resultado:
                st.session_state.resultado = None
                st.session_state.variante = None
                st.error(resultado["error"])
                if resultado.get("sugerencia"):
                    st.info(f"💡 {resultado['sugerencia']}")
            else:
                st.session_state.resultado = resultado
                st.session_state.variante = None
        except Exception as exc:
            st.error(f"No se ha podido buscar el ejercicio: {exc}")


# =========================================================
# MOSTRAR EJERCICIO
# =========================================================

resultado = st.session_state.resultado
if resultado:
    st.divider()
    st.subheader(f"📘 Ejercicio {resultado['id']}")

    col1, col2, col3 = st.columns(3)
    col1.metric("🎯 Concepto principal", resultado["concepto_principal"])
    col2.metric("📚 Tema", resultado["dominio"])
    tipo_texto = "Examen" if resultado.get("tipo") == "examen" else "Práctica"
    col3.metric("📝 Tipo", tipo_texto)

    if resultado.get("relevancia") is not None:
        st.metric(
            "🔎 Relevancia",
            f"{resultado['relevancia']} conceptos",
            help=(
                "Número de conceptos del ejercicio que coinciden con los "
                "seleccionados o con los conceptos relacionados obtenidos del grafo."
            ),
        )

    if resultado.get("conceptos"):
        with st.expander("🔗 Conceptos relacionados"):
            for concepto in resultado["conceptos"]:
                st.write(f"• {concepto}")

    st.markdown("## 📝 Enunciado")
    st.write(resultado["enunciado"])

    if resultado.get("codigo_inicial"):
        st.markdown("## 💻 Código inicial")
        st.code(resultado["codigo_inicial"], language="python")

    if mostrar_solucion and resultado.get("solucion"):
        with st.expander("✅ Mostrar solución"):
            st.code(resultado["solucion"], language="python")

    # =====================================================
    # CONTEXTUALIZACIÓN REMOTA (REQUIERE API ACCESIBLE)
    # =====================================================

    st.divider()
    st.subheader("✨ Variante contextualizada mediante IA")
    st.write(
        "La búsqueda anterior se realiza localmente. Esta función envía "
        "el ejercicio a la API de la universidad para contextualizarlo "
        "mediante Mistral."
    )

    contextos = [
        "Videojuegos", "Música", "Deportes", "Astronomía", "Ciencia",
        "Cocina", "Medio ambiente", "Redes sociales", "Vida cotidiana",
        "Educación", "Personalizado",
    ]
    contexto_seleccionado = st.selectbox("Selecciona un contexto", contextos)

    if contexto_seleccionado == "Personalizado":
        contexto_final = st.text_input(
            "Especifica el contexto",
            placeholder="Ej.: videojuegos de estrategia, exploración espacial...",
        )
    else:
        contexto_final = contexto_seleccionado

    if not API_URL:
        st.info(
            "La contextualización todavía no está configurada. "
            "Cuando dispongas de una URL pública y segura de la API de la URJC, "
            "añádela como secreto API_URL en Streamlit Cloud."
        )
    elif st.button("✨ Generar variante con IA", use_container_width=True):
        if not contexto_final.strip():
            st.warning("Debes especificar un contexto.")
        else:
            payload = {
                "ejercicio": resultado,
                "contexto": contexto_final.strip(),
                "solucion": mostrar_solucion,
            }
            try:
                with st.spinner("🤖 Generando variante mediante Mistral..."):
                    response = requests.post(
                        f"{API_URL}/ejercicio/contextualizar",
                        json=payload,
                        timeout=REQUEST_TIMEOUT,
                    )
                response.raise_for_status()
                variante = response.json()

                if "error" in variante:
                    st.session_state.variante = None
                    st.error(variante["error"])
                else:
                    st.session_state.variante = variante
            except requests.exceptions.Timeout:
                st.error(
                    "La generación ha tardado demasiado. "
                    "El modelo puede estar ocupado; inténtalo de nuevo."
                )
            except requests.exceptions.RequestException as exc:
                st.error(
                    "No se ha podido conectar con la API de contextualización. "
                    f"Detalle: {exc}"
                )
            except ValueError:
                st.error("La API ha devuelto una respuesta que no es JSON válido.")

# Mostrar variante guardada incluso después de un rerun
variante = st.session_state.variante
if variante:
    st.divider()
    st.subheader("✨ Variante contextualizada mediante IA")
    st.markdown("### 🌎 Contexto")
    st.info(variante.get("contexto", "Contexto personalizado"))

    st.markdown("### 📝 Nuevo enunciado")
    st.write(variante.get("enunciado", ""))

    if variante.get("codigo_inicial"):
        st.markdown("### 💻 Código inicial")
        st.code(variante["codigo_inicial"], language="python")

    if mostrar_solucion and variante.get("solucion"):
        with st.expander("✅ Mostrar solución"):
            st.code(variante["solucion"], language="python")

    if st.session_state.resultado:
        with st.expander("ℹ️ Ejercicio original"):
            original = st.session_state.resultado
            st.write(f"**ID:** {original['id']}")
            st.write(original["enunciado"])
