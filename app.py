import streamlit as st
import requests

st.title("Asistente de ejercicios")

consulta = st.text_input(
    "¿Qué ejercicio quieres?"
)

if st.button("Buscar"):

    response = requests.post(
        "http://localhost:8000/ejercicio",
        json={
            "consulta": consulta
        }
    )

    resultado = response.json()

    st.write(resultado)