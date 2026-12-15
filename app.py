import streamlit as st
from supabase import create_client
from datetime import datetime
from zoneinfo import ZoneInfo

GRUPOS = {
    "💕 Amor": ["Diego", "Ariette"],
}
supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

USUARIOS = {
    "Diego": "1111",
    "Ariette": "2222",
    "User3": "3333",
    "User2": "4444",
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

#opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
#para_quien = st.sidebar.selectbox("💬 Chatear con:", opciones)
grupo = st.sidebar.selectbox("💬 Elige grupo:", list(GRUPOS.keys()))

st.write(f"Hola **{yo}** 👋")

respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
mensajes = list(reversed(respuesta.data))

for m in mensajes:
#    para = m.get("para") or "Todos"
#   if para_quien == "Todos":
#        if para != "Todos": continue
#    else:
#        if not ((m["nombre"] == yo and para == para_quien) or (m["nombre"] == para_quien and para == yo)): continue
    if m.get("para") != grupo: continue
    if yo not in GRUPOS[grupo]: continue
    hora = ""
    if m.get("created_at"):
        dt = datetime.fromisoformat(m["created_at"].replace("Z", "+00:00"))
        hora = dt.astimezone(ZoneInfo("America/Santiago")).strftime("%H:%M")
    st.markdown(f"**{m['nombre']} ({hora}):** {m['texto']}")

st.divider()
#nuevo = st.text_input("Escribe tu mensaje...", key="caja")
#if st.button("Enviar 📩"):
#    if nuevo.strip() != "":
 #       supabase.table("mensajes").insert({"nombre": yo, "para": para_quien, "texto": nuevo}).execute()
  #      st.rerun()
with st.form("form_mensaje", clear_on_submit=True):
    nuevo = st.text_input("Escribe tu mensaje...")
    enviar = st.form_submit_button("Enviar 📩")
    if enviar and nuevo.strip() != "":
        supabase.table("mensajes").insert({"nombre": yo, "para": grupo, "texto": nuevo}).execute()
#        st.rerun()
