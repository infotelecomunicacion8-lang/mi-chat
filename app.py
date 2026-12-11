import streamlit as st
from supabase import create_client
import time

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

st.set_page_config(page_title="Chat Grupo", page_icon="💬")
st.title("💬 Chat del choro Diego con Ariette")

if "nombre" not in st.session_state:
    st.session_state.nombre = ""

if st.session_state.nombre == "":
    nombre = st.text_input("¿Cómo te llamas?")
    if st.button("Entrar al chat"):
        if nombre.strip() != "":
            st.session_state.nombre = nombre
            st.rerun()
    st.stop()

st.write(f"Hola **{st.session_state.nombre}** 👋")

respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
mensajes = list(reversed(respuesta.data))

for m in mensajes:
    hora = m.get("created_at", "")[11:16] if m.get("created_at") else ""
    st.markdown(f"**{m['nombre']} ({hora}):** {m['texto']}")

st.divider()
nuevo = st.text_input("Escribe tu mensaje...", key="caja")
if st.button("Enviar 📩"):
    if nuevo.strip() != "":
        supabase.table("mensajes").insert({"nombre": st.session_state.nombre, "texto": nuevo}).execute()
        st.rerun()

time.sleep(3)
st.rerun()
