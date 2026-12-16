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
    [data-testid="stAppDeployButton"] {display: none;}
    button[kind="primary"] {
        background-color: #00C853 !important;
        color: white !important;
        border: none !important;
        font-weight: bold !important;
    }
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
            try:
                r = supabase.table("ultimo_visto").select("*").eq("usuario", nombre).execute()
                if r.data and r.data[0]["ultimo_id"] != 0:
                    st.session_state.ultimo_id = r.data[0]["ultimo_id"]
                else:
                    # Primera vez: marco todo lo que ya hay como leído
                    rm = supabase.table("mensajes").select("id").order("id", desc=True).limit(1).execute()
                    max_id = rm.data[0]["id"] if rm.data else 0
                    st.session_state.ultimo_id = max_id
                    supabase.table("ultimo_visto").upsert({"usuario": nombre, "ultimo_id": max_id}).execute()
            except Exception as e:
                st.error(f"❌ Error con ultimo_visto: {e}. ¿Creaste la tabla en Supabase?")
                st.session_state.ultimo_id = 0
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
        try:
            supabase.table("ultimo_visto").upsert({"usuario": yo, "ultimo_id": st.session_state.get("ultimo_id", 0)}).execute()
        except Exception as e:
            st.error(f"Error al guardar: {e}")
        del st.session_state.usuario
        if "ultimo_id" in st.session_state:
            del st.session_state.ultimo_id
        if "avisos" in st.session_state:
            del st.session_state.avisos
        st.rerun()

opciones = ["Todos"] + [u for u in USUARIOS.keys() if u != yo]
para_quien = st.selectbox("💬 Chatear con:", opciones, key="chat_actual")

st.write(f"-----   INICIO CHAT   -----")

if "ultimo_id" not in st.session_state:
    st.session_state.ultimo_id = 0
if "avisos" not in st.session_state:
    st.session_state.avisos = {}

@st.fragment(run_every="5s")
def mostrar_mensajes():
    respuesta = supabase.table("mensajes").select("*").order("id", desc=True).limit(50).execute()
    mensajes = list(reversed(respuesta.data))

    es_primera_vez = (st.session_state.ultimo_id == 0)
    for m in mensajes:
        if not es_primera_vez and m["id"] > st.session_state.ultimo_id and m["nombre"] != yo:
            para_m = m.get("para") or "Todos"
            if para_m == "Todos" and yo not in GRUPOS["Todos"]:
                continue
            if para_quien == "Todos":
                es_de_este = (para_m == "Todos")
            else:
                es_de_este = (m["nombre"] == para_quien and para_m == yo)
            if not es_de_este:
                if para_m == "Todos":
                    st.session_state.avisos["Todos"] = True
                else:
                    st.session_state.avisos[m["nombre"]] = True
                components.html("""
                <audio autoplay>
                    <source src="https://www.soundjay.com/buttons/beep-07a.mp3" type="audio/mpeg">
                </audio>
                <div onclick="this.remove()" style="position:fixed;top:60px;right:15px;background:#00C853;color:white;padding:12px 18px;border-radius:12px;font-family:sans-serif;font-size:15px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,0.3);z-index:999999;">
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
        nuevo_max = max(m["id"] for m in mensajes)
        if nuevo_max != st.session_state.ultimo_id:
            st.session_state.ultimo_id = nuevo_max
            try:
                supabase.table("ultimo_visto").upsert({"usuario": yo, "ultimo_id": nuevo_max}).execute()
            except Exception as e:
                st.error(f"Error al guardar leído: {e}")

    if para_quien in st.session_state.avisos:
        del st.session_state.avisos[para_quien]

    for chat_aviso in list(st.session_state.avisos.keys()):
        if chat_aviso == "Todos":
            texto = "🔔 ¡Te llegó un mensaje nuevo en Todos! - 👉"
        else:
            texto = f"🔔 ¡Te llegó un mensaje nuevo de {chat_aviso}! - Toca aquí para ir 👉"
        if st.button(texto, key=f"aviso_{chat_aviso}", type="primary"):
            st.session_state.chat_actual = chat_aviso
            if chat_aviso in st.session_state.avisos:
                del st.session_state.avisos[chat_aviso]
            st.rerun(scope="fragment")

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
