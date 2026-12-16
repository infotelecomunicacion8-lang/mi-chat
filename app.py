import streamlit as st
from supabase import create_client
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit.components.v1 as components

GRUPOS = {
    "Todos": ["Diego", "0"],
}

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

USUARIOS = {
    "Diego": "1111",
    "0": "2222",
    "User3": "3333",
    "User2": "4444",
    "User1": "5555",
    "Demo" : "6789"
}

st.set_page_config(page_title="Chat grupal pa los vios", page_icon="💬")

st.markdown("""
<style>
    footer {visibility: hidden;}
    [data-testid="stSidebarCollapsedControl"] {display: none;}
</style>
""", unsafe_allow_html=True)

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

col1, col2 = st.columns([3,1])
with col1:
    st.write(f"Sesion **{yo}** 👋")
with col2:
    if st.button("Salir"):
        del st.session_state.usuario
        st.rerun()

opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
para_quien = st.selectbox("💬 Chatear con:", opciones, key="chat_actual")

st.write(f"-----   INICIO CHAT   -----")

if "ultimo_id" not in st.session_state:
    st.session_state.ultimo_id = 0
if "aviso_chat" not in st.session_state:
    st.session_state.aviso_chat = None

if st.session_state.aviso_chat == para_quien:
    st.session_state.aviso_chat = None

if st.session_state.aviso_chat:
    if st.session_state.aviso_chat == "Todos":
        texto_aviso = "🔔 ¡Te llegó un mensaje nuevo en Todos!"
    else:
        texto_aviso = f"🔔 ¡Te llegó un mensaje nuevo de {st.session_state.aviso_chat}!"
    if st.button(texto_aviso + "  -  Toca aquí para ir 👉"):
        st.session_state.chat_actual = st.session_state.aviso_chat
        st.session_state.aviso_chat = None
        st.rerun()

@st.fragment(run_every="5s")
def mostrar_mensajes():
    respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
    mensajes = list(reversed(respuesta.data))

    for m in mensajes:
        if m["id"] > st.session_state.ultimo_id and m["nombre"] != yo:
            para_m = m.get("para") or "Todos"

            # --- ARREGLO: si no eres del grupo Todos, ignora mensajes de Todos ---
            if para_m == "Todos" and yo not in GRUPOS["Todos"]:
                continue

            if para_quien == "Todos":
                es_de_este = (para_m == "Todos")
                chat_del_aviso = "Todos"
            else:
                es_de_este = (m["nombre"] == para_quien and para_m == yo)
                chat_del_aviso = m["nombre"]

            if not es_de_este:
                st.session_state.aviso_chat = chat_del_aviso
                components.html("""
                <audio autoplay>
                    <source src="https://www.soundjay.com/buttons/beep-07a.mp3" type="audio/mpeg">
                </audio>
                <div onclick="this.remove()" style="position:fixed;top:60px;right:15px;background:#ff4b4b;color:white;padding:12px 18px;border-radius:12px;font-family:sans-serif;font-size:15px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,0.3);z-index:999999;">
                    🔔 ¡Mensaje nuevo! <b>(tocar para cerrar)</b>
                </div>
                <script>
                    setTimeout(() => {
                        document.querySelectorAll('div').forEach(d => {
                            if(d.innerText && d.innerText.includes('Mensaje nuevo')) d.remove();
                        });
                    }, 8000);
                </script>
                """, height=0)

    if mensajes:
        st.session_state.ultimo_id = max(m["id"] for m in mensajes)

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

mostrar_mensajes()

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
