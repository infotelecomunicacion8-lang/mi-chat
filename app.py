import streamlit as st
from supabase import create_client
from datetime import datetime

st.set_page_config(page_title="Chat Vios", page_icon="💬")

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

# ---------- SESION ----------
if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "ultimo_id" not in st.session_state:
    st.session_state.ultimo_id = 0
if "avisos" not in st.session_state:
    st.session_state.avisos = {}
if "chat_actual" not in st.session_state:
    st.session_state.chat_actual = "Todos"

# ---------- FUNCIONES ----------
def guardar_ultimo(yo):
    try:
        supabase.table("ultimo_visto").upsert(
            {"usuario": yo, "ultimo_id": st.session_state.ultimo_id},
            on_conflict="usuario"
        ).execute()
    except Exception as e:
        pass

@st.fragment(run_every="5s")
def mostrar_avisos():
    yo = st.session_state.usuario
    para_quien = st.session_state.chat_actual

    # Si ya estoy en ese chat, borro su aviso
    if para_quien in st.session_state.avisos:
        del st.session_state.avisos[para_quien]

    if st.session_state.avisos:
        with st.container(border=True):
            st.markdown("**🔔 Avisos**")
            for chat_aviso in list(st.session_state.avisos.keys()):
                if chat_aviso == "Todos":
                    texto = "🔔 ¡Te llegó un mensaje nuevo en Todos! - 👉"
                else:
                    texto = f"🔔 ¡Te llegó un mensaje nuevo de {chat_aviso}! - Toca aquí para ir 👉"
                if st.button(texto, key=f"aviso_{chat_aviso}", type="primary", use_container_width=True):
                    st.session_state.chat_actual = chat_aviso
                    if chat_aviso in st.session_state.avisos:
                        del st.session_state.avisos[chat_aviso]
                    st.rerun()

@st.fragment(run_every="5s")
def mostrar_mensajes():
    yo = st.session_state.usuario
    para_quien = st.session_state.chat_actual

    try:
        r = supabase.table("mensajes").select("*").order("id").execute()
        mensajes = r.data or []
    except Exception as e:
        st.error(f"Error al cargar: {e}")
        return

    # --- DETECTAR MENSAJES NUEVOS ---
    if mensajes:
        nuevo_max = max(m["id"] for m in mensajes)
        es_primera_vez = (st.session_state.ultimo_id == 0)

        for m in mensajes:
            if m["id"] > st.session_state.ultimo_id and m.get("de") != yo:
                para_m = m.get("para") or "Todos"
                es_de_este = (para_m == para_quien)

                if not es_de_este and not es_primera_vez:
                    # Solo avisar si el mensaje es para mi o es de Todos
                    if para_m == "Todos" or para_m == yo:
                        st.session_state.avisos[para_m] = True

        if nuevo_max != st.session_state.ultimo_id:
            st.session_state.ultimo_id = nuevo_max
            guardar_ultimo(yo)

    # --- FILTRAR MENSAJES PARA MOSTRAR ---
    if para_quien == "Todos":
        filtrados = [m for m in mensajes if not m.get("para") or m.get("para") == "Todos"]
    else:
        filtrados = [
            m for m in mensajes
            if (m.get("de") == yo and m.get("para") == para_quien)
            or (m.get("de") == para_quien and m.get("para") == yo)
        ]

    # --- MOSTRAR CHAT ---
    if not filtrados:
        st.info("Sin mensajes todavía. Escribe el primero 👇")
    else:
        for m in filtrados:
            de = m.get("de") or m.get("usuario") or "?"
            texto = m.get("texto") or m.get("mensaje") or ""
            st.markdown(f"**{de}**: {texto}")

# ---------- LOGIN ----------
if not st.session_state.usuario:
    st.title("💬 Chat Vios")
    st.write("Entra con tu nombre")

    nombre = st.text_input("Tu nombre", key="login_nombre")
    if st.button("Entrar", type="primary", use_container_width=True):
        if nombre.strip():
            yo = nombre.strip()
            st.session_state.usuario = yo
            st.session_state.avisos = {}
            st.session_state.chat_actual = "Todos"

            # Cargar hasta donde iba
            try:
                r = supabase.table("ultimo_visto").select("*").eq("usuario", yo).execute()
                if r.data and r.data[0].get("ultimo_id"):
                    st.session_state.ultimo_id = r.data[0]["ultimo_id"]
                else:
                    r2 = supabase.table("mensajes").select("id").order("id", desc=True).limit(1).execute()
                    max_id = r2.data[0]["id"] if r2.data else 0
                    st.session_state.ultimo_id = max_id
                    guardar_ultimo(yo)
            except Exception as e:
                st.session_state.ultimo_id = 0

            st.rerun()
    st.stop()

# ---------- CHAT ----------
yo = st.session_state.usuario

st.title("💬 Chat Vios")
st.write(f"Hola, **{yo}** 👋")

if st.button("Salir"):
    guardar_ultimo(yo)
    st.session_state.usuario = None
    st.session_state.ultimo_id = 0
    st.session_state.avisos = {}
    st.session_state.chat_actual = "Todos"
    st.rerun()

# Lista de chats: Todos + todos los usuarios que han escrito
try:
    r = supabase.table("mensajes").select("de").execute()
    usuarios = sorted(set(m["de"] for m in (r.data or []) if m.get("de") and m["de"] != yo))
except:
    usuarios = []

opciones = ["Todos"] + usuarios
# Agregar User3 y Diego si aun no salen, para que puedas elegirlos altiro
for extra in ["User3", "Diego"]:
    if extra != yo and extra not in opciones:
        opciones.append(extra)

st.session_state.chat_actual = st.selectbox(
    "Chat con:",
    opciones,
    index=opciones.index(st.session_state.chat_actual) if st.session_state.chat_actual in opciones else 0,
    key="chat_actual_select"
)
# Sincronizar la clave que usan los fragments
st.session_state.chat_actual = st.session_state.chat_actual_select

para_quien = st.session_state.chat_actual

# Avisos en su cajita arriba, aparte del chat
mostrar_avisos()

st.divider()

# Chat abajo
mostrar_mensajes()

st.divider()

# ---------- ENVIAR ----------
with st.form("enviar", clear_on_submit=True):
    msg = st.text_input("Escribe un mensaje")
    enviar = st.form_submit_button("Enviar", type="primary", use_container_width=True)

    if enviar and msg.strip():
        try:
            supabase.table("mensajes").insert({
                "de": yo,
                "texto": msg.strip(),
                "para": para_quien
            }).execute()
            st.rerun()
        except Exception as e:
            st.error(f"No se pudo enviar: {e}")
