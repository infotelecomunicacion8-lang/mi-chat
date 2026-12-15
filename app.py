import streamlit as st
from supabase import create_client

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

USUARIOS = {
    "Diego": "1111",
    "Ariette": "2222",
    "Jaime": "3333",
    "Pili": "4444",
    "User1": "5555",
}

st.set_page_config(page_title="Chat Grupo", page_icon="💬")
st.title("💬 Chat del choro Diego con Ariette")

if "usuario" not in st.session_state:
    st.subheader("🔒 Ingresa")
    nombre = st.text_input("Tu nombre")
    clave = st.text_input("Tu contraseña", type="password")
    if st.button("Entrar al chat"):
        if nombre in USUARIOS and USUARIOS[nombre] == clave:
            st.session_state.usuario = nombre
            st.rerun()
        else:
            st.error("❌ Nombre o contraseña incorrectos, o no tienes acceso")
    st.stop()

yo = st.session_state.usuario
st.sidebar.write(f"Hola, **{yo}** 👋")
if st.sidebar.button("Cerrar sesión"):
    del st.session_state.usuario
    st.rerun()

opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
para_quien = st.sidebar.selectbox("💬 Chatear con:", opciones)

st.write(f"Hola **{yo}** 👋")

respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
mensajes = list(reversed(respuesta.data))

for m in mensajes:
    para = m.get("para") or "Todos"
    if para_quien == "Todos":
        if para != "Todos": continue
    else:
        if not ((m["nombre"] == yo and para == para_quien) or (m["nombre"] == para_quien and para == yo)): continue
    hora = m.get("created_at", "")[11:16] if m.get("created_at") else ""
    st.markdown(f"**{m['nombre']} ({hora}):** {m['texto']}")

if st.button("🔄 Actualizar"):
    st.rerun()

st.divider()
nuevo = st.text_input("Escribe tu mensaje...", key="caja")
if st.button("Enviar 📩"):
    if nuevo.strip() != "":
        supabase.table("mensajes").insert({"nombre": yo, "para": para_quien, "texto": nuevo}).execute()
        st.rerun()
