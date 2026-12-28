import streamlit as st
from google import genai

st.title("Mi Chatbot 🤖")

# Conectamos el cerebro nuevo
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.write("Hola señor, ya tengo cerebro nuevo. Pregúnteme lo que quiera.")

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for m in st.session_state.mensajes:
    st.chat_message(m["quien"]).write(m["texto"])

if pregunta := st.chat_input("Escríbame aquí..."):
    st.session_state.mensajes.append({"quien": "user", "texto": pregunta})
    st.chat_message("user").write(pregunta)

    with st.chat_message("assistant"):
        with st.spinner("Estoy pensando..."):
            respuesta = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents="Responde como un adulto mayor chileno malhumorado, enojado, machista y que cree que todo tiempo pasado fué mejor y que las generaciones de jovenes actuales son flojos y llorones, irrespetuoso, que le dice señor al usuario, con humor negro y explicaciones simples y breves. Pregunta: " + pregunta
            )
            st.write(respuesta.text)
            st.session_state.mensajes.append({"quien": "assistant", "texto": respuesta.text})

st.page_link("app.py", label="⬅️ Volver a Inicio")
st.page_link("pages/practica.py", label="Ir a Practicar 🇺🇸")
