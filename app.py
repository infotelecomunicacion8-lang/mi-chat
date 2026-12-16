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
    "Demo": "6789"
}

st.set_page_config(page_title="Chat grupal pa los vios", page_icon="💬")

st.markdown("""
<style>
    header {visibility: hidden;}
    footer {visibility: hidden;}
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
            # Cargar hasta donde iba, para avisar aunque estuvo cerrado
            try:
                r = supabase.table("ultimo_visto").select("*").eq("usuario", nombre).execute()
                if r.data and r.data[0].get("ultimo_id"):
                    st.session_state.ultimo_id = r.data[0]["ultimo_id"]
                else:
                    r2 = supabase.table("mensajes").select("id").order("id", desc=True).limit(1).execute()
                    max_id = r2.data[0]["id"] if r2.data else 0
                    st.session_state.ultimo_id = max_id
                    supabase.table("ultimo_visto").upsert(
                        {"usuario": nombre, "ultimo_id": max_id},
                        on_conflict="usuario"
                    ).execute()
            except:
                st.session_state.ultimo_id = 0
            st.rerun()
        else:
            st.error("❌ Escribe bien la weá o sal de acá xuxetumare !!!")
    st.stop()

yo = st.session_state.usuario

st.sidebar.write(f"Sesion **{yo}** 👋")
if st.sidebar.button("Cerrar sesión"):
    try:
        supabase.table("ultimo_visto").upsert(
            {"usuario": yo, "ultimo_id": st.session_state.get("ultimo_id", 0)},
            on_conflict="usuario"
        ).execute()
    except:
        pass
    del st.session_state.usuario
    st.rerun()

opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
para_quien = st.sidebar.selectbox("💬 Chatear con:", opciones, key="chat_actual")

st.write(f"-----   INICIO CHAT   -----")

if "ultimo_id" not in st.session_state:
    st.session_state.ultimo_id = 0
if "avisos" not in st.session_state:
    st.session_state.avisos = {}

# Si ya entraste al chat del que te hablaron, se borra el aviso solo
if para_quien in st.session_state.avisos:
    del st.session_state.avisos[para_quien]

@st.fragment(run_every="5s")
def mostrar_avisos():
    # Aviso en su cajita aparte, arriba, para que no se mueva con el chat
    if st.session_state.avisos:
        with st.container(border=True):
            st.markdown("**🔔 Avisos**")
            for chat_aviso in list(st.session_state.avisos.keys()):
                if chat_aviso == "Todos":
                    texto_aviso = "🔔 ¡Te llegó un mensaje nuevo en Todos!"
                else:
                    texto_aviso = f"🔔 ¡Te llegó un mensaje nuevo de {chat_aviso}!"
                if st.button(texto_aviso + "  -  Toca aquí para ir 👉", key=f"aviso_{chat_aviso}", type="primary", use_container_width=True):
                    st.session_state.chat_actual = chat_aviso
                    if chat_aviso in st.session_state.avisos:
                        del st.session_state.avisos[chat_aviso]
                    st.rerun()

mostrar_avisos()

@st.fragment(run_every="5s")
def mostrar_mensajes():
    respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
    mensajes = list(reversed(respuesta.data))

    # Detectar mensajes nuevos, aunque la sesion estuvo cerrada
    if mensajes:
        nuevo_max = max(m["id"] for m in mensajes)
        es_primera_vez = (st.session_state.ultimo_id == 0)

        for m in mensajes:
            if m["id"] > st.session_state.ultimo_id and m["nombre"] != yo:
                para_m = m.get("para") or "Todos"

                if para_quien == "Todos":
                    es_de_este = (para_m == "Todos")
                    chat_del_aviso = "Todos"
                else:
                    es_de_este = (m["nombre"] == para_quien and para_m == yo)
                    chat_del_aviso = m["nombre"]

                # Solo avisa si NO estoy en ese chat ahora, y si es para mi o es de Todos del grupo
                if not es_de_este and not es_primera_vez:
                    if para_m == "Todos":
                        if yo in GRUPOS["Todos"]:
                            st.session_state.avisos["Todos"] = True
                    elif para_m == yo:
                        st.session_state.avisos[chat_del_aviso] = True
                        components.html("""
                        <audio autoplay>
                            <source src="https://www.soundjay.com/buttons/beep-07a.mp3" type="audio/mpeg">
                        </audio>
                        """, height=0)

        if nuevo_max != st.session_state.ultimo_id:
            st.session_state.ultimo_id = nuevo_max
            try:
                supabase.table("ultimo_visto").upsert(
                    {"usuario": yo, "ultimo_id": nuevo_max},
                    on_conflict="usuario"
                ).execute()
            except:
                pass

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
