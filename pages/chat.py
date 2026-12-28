import streamlit as st
from supabase import create_client
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit.components.v1 as components
import html

GRUPOS = {
    "Todos": ["Diego", "Ariette"],
}

# 👇 AQUÍ EDITAS A MANO QUIÉN VE A QUIÉN
# Si le sacas un nombre a un usuario, ese chat ya no le aparece
CHATS_PERMITIDOS = {
    "Diego": ["Todos", "Ariette", "User3", "Jaime", "Demo","Pili"],
    "Ariette": ["Todos", "Diego", "User3"],
    "Pili": [ "Diego", "Jaime", "Pili", "Demo", "Ariette"],
    "Jaime": [ "Diego", "User3", "Demo"],
    "User": [ "Diego", "User3", "Demo"],
    "Demo": [ "Diego", "User3", "Jaime" ],
}

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

USUARIOS = {
    "Diego": "1111",
    "Ariette": "3453",
    "Pili": "3333",
    "Jaime": "4444",
    "User": "5555",
    "Demo": "6789"
}

st.set_page_config(page_title="Chat grupal pa los vios", page_icon="💬")

st.markdown("""
<style>
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .st-key-header_fijo {
        position: fixed;
        top: 0;
        left: 1rem;
        right: 1rem;
        z-index: 999;
        background-color: #0e1117;
        padding-top: 0.5rem;
        padding-bottom: 0.5rem;
        box-sizing: border-box;
        max-width: calc(100vw - 2rem);
    }
    @media (min-width: 768px) {
        .st-key-header_fijo {
            left: 22rem;
            right: 3rem;
            max-width: none;
        }
    }
    .st-key-header_fijo * {
        box-sizing: border-box;
    }
    .st-key-header_fijo button {
        white-space: normal;
        height: auto;
        min-height: 2.5rem;
        word-break: break-word;
        max-width: 100%;
    }
    .block-container {
        padding-top: 7rem;
        padding-bottom: 1rem;
    }
    .st-key-header_fijo [data-testid="stSelectbox"] {
        max-width: 300px;
    }
    .st-key-avisos_caja {
        max-width: 300px;
    }
    div[data-baseweb="popover"] {
        max-width: 300px !important;
    }
    [data-testid="stVerticalBlock"] {
        gap: 0.6rem;
    }
    hr {
        margin-top: 0.3rem;
        margin-bottom: 0.3rem;
    }
    [data-testid="stMarkdownContainer"] p {
        margin-bottom: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

# 👇 Función que baja la pantalla hasta el final al instante
def bajar_al_final():
    components.html("""
    <script>
        function bajar() {
            var doc = window.parent.document;
            var final = doc.getElementById('final_chat');
            if (final) {
                final.scrollIntoView({behavior: 'auto', block: 'end'});
            }
            var selectores = [
                '[data-testid="stMain"]',
                '[data-testid="stAppViewContainer"]',
                'section.main',
                '.main',
                'main'
            ];
            selectores.forEach(function(s) {
                var el = doc.querySelector(s);
                if (el) {
                    el.scrollTop = el.scrollHeight;
                }
            });
            doc.documentElement.scrollTop = doc.documentElement.scrollHeight;
            doc.body.scrollTop = doc.body.scrollHeight;
        }
        bajar();
        var veces = 0;
        var intervalo = setInterval(function() {
            bajar();
            veces++;
            if (veces > 10) {
                clearInterval(intervalo);
            }
        }, 300);
    </script>
    """, height=0)

if "usuario" not in st.session_state:
    st.title("💬 Chat del choro Diego y que tanta weá")
    st.page_link("app.py", label="⬅️ Volver a Inicio")
    st.subheader("🔒 Ingresa")
    nombre = st.text_input("Tu nombre")
    clave = st.text_input("Tu contraseña", type="password")
    if st.button("Entrar al chat"):
        if nombre in USUARIOS and USUARIOS[nombre] == clave:
            st.session_state.usuario = nombre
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

if "ultimo_id" not in st.session_state:
    st.session_state.ultimo_id = 0
if "avisos" not in st.session_state:
    st.session_state.avisos = {}

# 👇 Avisos: si no hay, no dibuja nada y no ocupa espacio
@st.fragment(run_every="3s")
def mostrar_avisos():
    if st.session_state.avisos:
        with st.container(border=True, key="avisos_caja"):
            st.markdown("**🔔 Avisos**")
            for chat_aviso in list(st.session_state.avisos.keys()):
                if chat_aviso == "Todos":
                    texto_aviso = "🔔 Mensaje nuevo en Todos 👉"
                else:
                    texto_aviso = f"🔔 Mensaje nuevo de {chat_aviso} 👉"
                if st.button(texto_aviso, key=f"aviso_{chat_aviso}", type="primary", use_container_width=True):
                    st.session_state.chat_actual = chat_aviso
                    if chat_aviso in st.session_state.avisos:
                        del st.session_state.avisos[chat_aviso]
                    st.rerun()

# 👇 Esta parte queda fija arriba
with st.container(key="header_fijo"):
    col1, col2 = st.columns([1, 3])
    col1.write(f"Sesion **{yo}** 👋")
    if col2.button("Cerrar sesión"):
        try:
            supabase.table("ultimo_visto").upsert(
                {"usuario": yo, "ultimo_id": st.session_state.get("ultimo_id", 0)},
                on_conflict="usuario"
            ).execute()
        except:
            pass
        del st.session_state.usuario
        st.rerun()

    # 👇 Alerta aquí: bajo Cerrar sesión y arriba de Chatear con
    mostrar_avisos()

    opciones = [c for c in CHATS_PERMITIDOS.get(yo, []) if c != yo]
    if not opciones:
        opciones = ["Todos"]
    if "chat_actual" in st.session_state and st.session_state.chat_actual not in opciones:
        st.session_state.chat_actual = opciones[0]

    para_quien = st.selectbox("💬 Chatear con:", opciones, key="chat_actual")

st.write(f"-----   INICIO CHAT   -----")
st.markdown('<div style="height: 1rem"></div>', unsafe_allow_html=True)

if para_quien in st.session_state.avisos:
    del st.session_state.avisos[para_quien]

@st.fragment(run_every="3s")
def mostrar_mensajes():
    respuesta = supabase.table("mensajes").select("*").order("id").execute()
    mensajes = respuesta.data

    if mensajes:
        nuevo_max = max(m["id"] for m in mensajes)
        es_primera_vez = (st.session_state.ultimo_id == 0)

        for m in mensajes:
            if m["id"] > st.session_state.ultimo_id and m["nombre"] != yo:
                para_m = m.get("para") or "Todos"

                if para_m == "Todos":
                    es_de_este = (para_quien == "Todos")
                    chat_del_aviso = "Todos"
                else:
                    es_de_este = (para_quien == m["nombre"] and para_m == yo)
                    chat_del_aviso = m["nombre"]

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

    cantidad_visible = 0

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
        # 👇 Yo blanco, el otro verde clarito
        color = "#ffffff" if m["nombre"] == yo else "#7dff9a"
        texto_seguro = html.escape(m["texto"])
        st.markdown(
            f'<span style="color:{color}"><b>{m["nombre"]} ({hora}):</b> {texto_seguro}</span>',
            unsafe_allow_html=True
        )
        cantidad_visible += 1

    clave_cantidad = f"cantidad_{para_quien}"
    cambio_de_chat = st.session_state.get("chat_anterior") != para_quien
    if cambio_de_chat:
        st.session_state["chat_anterior"] = para_quien

    if cambio_de_chat or st.session_state.get(clave_cantidad) != cantidad_visible:
        st.session_state[clave_cantidad] = cantidad_visible
        bajar_al_final()

mostrar_mensajes()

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

st.page_link("app.py", label="⬅️ Volver a Inicio")

# 👇 Marca invisible del final + bajar siempre al entrar
st.markdown('<div id="final_chat"></div>', unsafe_allow_html=True)
bajar_al_final()
