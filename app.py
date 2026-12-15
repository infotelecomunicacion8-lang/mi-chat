import streamlit as st
from supabase import create_client
from datetime import datetime
from zoneinfo import ZoneInfo

GRUPOS = {
    "Todos": ["Diego", "Ariette"],
}

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

USUARIOS = {
    "Diego": "1111",
    "Ariette": "2222",
    "User3": "3333",
    "User2": "4444",
    "User1": "5555",
    "Demo" : "6677"
}

st.set_page_config(page_title="Chat grupal pa los vios", page_icon="💬")
st.title("💬 Chat del choro Diego y que tanta weá")

if "usuario" not in st.session_state:
    st.subheader("🔒 Ingresa")
    nombre = st.text_input("Tu nombre")
    clave = st.text_input("Tu contraseña", type="password")
    if st.button("Entrar al chat"):
        if nombre in USUARIOS and USUARIOS[nombre] == clave:
            st.session_state.usuario = nombre
            st.rerun()
        else:
            st.error("❌ Escribe bien la weá o sal de acá xuxetumare !!!")
    st.stop()

yo = st.session_state.usuario

st.sidebar.write(f"Sesion **{yo}** 👋")
if st.sidebar.button("Cerrar sesión"):
    del st.session_state.usuario
    st.rerun()

opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
para_quien = st.sidebar.selectbox("💬 Chatear con:", opciones)

st.write(f"-----   INICIO CHAT   -----")

respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
mensajes = list(reversed(respuesta.data))

for m in mensajes:
    para = m.get("para") or "Todos"
    if para_quien == "Todos":
        if para != "Todos":
            continue
        if yo not in GRUPOS["Todos"]:
            continue
    else:
        if not ((m["nombre"] == yo and para == para_quien) or (m["nombre"] == para_quien and para == yo)):
            continue
    hora = ""
    if m.get("created_at"):
        dt = datetime.fromisoformat(m["created_at"].replace("Z", "+00:00"))
        hora = dt.astimezone(ZoneInfo("America/Santiago")).strftime("%H:%M")
    st.markdown(f"**{m['nombre']} ({hora}):** {m['texto']}")

st.divider()

if para_quien == "Todos" and yo not in GRUPOS["Todos"]:
    st.warning("🔒 No eres del grupo Todos. Solo puedes chatear en privado.")
else:
    if "contador" not in st.session_state:
        st.session_state.contador = 0

    nuevo = st.text_input("Escribe tu mensaje...", key=f"caja_{st.session_state.contador}")

    if st.button("Enviar 📩"):
        if nuevo.strip() != "":
            supabase.table("mensajes").insert({"nombre": yo, "para": para_quien, "texto": nuevo}).execute()
            st.session_state.contador += 1
            st.rerun()
