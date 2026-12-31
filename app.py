import streamlit as st
import requests
from supabase import create_client

supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

LANGUAGES = ["Español", "Inglés", "Portugués", "Francés", "Alemán", "Italiano",
             "Chino mandarín", "Japonés", "Coreano", "Ruso", "Árabe", "Hindi",
             "Neerlandés", "Polaco", "Turco", "Sueco", "Noruego", "Danés",
             "Finés", "Griego", "Checo", "Rumano", "Ucraniano", "Vietnamita",
             "Tailandés", "Indonesio", "Persa", "Hebreo", "Catalán", "Quechua"]
LEVELS = ["Principiante", "Intermedio", "Avanzado"]

st.set_page_config(layout="wide")

def enviar_aviso(destino, remitente):
    respuesta = requests.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={
            "accept": "application/json",
            "api-key": st.secrets["BREVO_API_KEY"],
            "content-type": "application/json",
        },
        json={
            "sender": {"name": "Práctica de página web", "email": st.secrets["GMAIL_USER"]},
            "to": [{"email": destino}],
            "subject": f"💬 Tiene un mensaje nuevo de {remitente}",
            "textContent": (
                f"Hola,\n\n{remitente} le envió un mensaje en Práctica de página web.\n"
                f"Entre a la página, inicie sesión y revise su correo interno para leerlo.\n"
            ),
        },
        timeout=20,
    )
    if respuesta.status_code >= 400:
        raise Exception(respuesta.text)

st.markdown("""
<style>
.header {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    padding: 28px 24px;
    border-radius: 16px;
    color: white;
    text-align: center;
    margin-bottom: 16px;
}
.header h1 { margin: 0; font-size: 32px; }
.header p { margin: 6px 0 0 0; opacity: 0.9; }
.aside {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    border-radius: 14px;
    padding: 14px 18px;
    color: white;
    font-weight: bold;
    font-size: 18px;
    letter-spacing: 1px;
    text-transform: uppercase;
    box-shadow: 0 4px 12px rgba(124, 58, 237, 0.35);
    margin-bottom: 10px;
}
.card-info h3 { margin: 0 0 8px 0; color: #111827; }
.card-info p { margin: 10px 0 0 0; color: #374151; }
.tag {
    display: inline-block;
    background: #eff6ff;
    color: #1d4ed8;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 13px;
    margin-right: 6px;
    margin-bottom: 4px;
}
.tag.green { background: #ecfdf5; color: #047857; }
.footer {
    margin-top: 30px;
    padding: 18px;
    border-top: 1px solid #e5e7eb;
    text-align: center;
    color: #6b7280;
    font-size: 13px;
}
.stButton > button { border-radius: 999px; }
div[class*="st-key-tarjeta"] {
    background: white !important;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    padding: 16px 18px;
    margin-bottom: 10px;
}
div[class*="st-key-tarjeta"] div {
    background: transparent !important;
}
div[class*="st-key-tarjeta"] label,
div[class*="st-key-tarjeta"] label p {
    color: #111827 !important;
}
div[class*="st-key-tarjeta"] [data-testid="stCaptionContainer"],
div[class*="st-key-tarjeta"] [data-testid="stCaptionContainer"] p {
    color: #111827 !important;
    font-weight: 600;
}
div[class*="st-key-tarjeta"] input,
div[class*="st-key-tarjeta"] textarea {
    color: #111827 !important;
    caret-color: #111827 !important;
    background: white !important;
}
div[class*="st-key-tarjeta"] input::placeholder,
div[class*="st-key-tarjeta"] textarea::placeholder {
    color: #9ca3af !important;
}
</style>
""", unsafe_allow_html=True)

# ================= HEADER =================
st.markdown("""
<div class="header">
    <h1>Práctica de página web 🇺🇸</h1>
    <p>Aquí se viene a webear</p>
</div>
""", unsafe_allow_html=True)

def pedir_idiomas_con_nivel(prefijo):
    wants = st.multiselect("Quiero aprender", LANGUAGES, key=f"{prefijo}_wants")
    partes = []
    for lang in wants:
        nivel = st.selectbox(f"Mi nivel en {lang}", LEVELS, key=f"{prefijo}_nivel_{lang}")
        partes.append(f"{lang} ({nivel})")
    return ", ".join(partes)

# ================= ASIDE + MAIN =================
aside, main = st.columns([1, 3])

with aside:
    st.markdown('<div class="aside">Menú</div>', unsafe_allow_html=True)
    if st.button("🇺🇸 Practicar", use_container_width=True):
        st.switch_page("pages/practica.py")
    if st.button("🤖 Chatbot", use_container_width=True):
        st.switch_page("pages/chatbot.py")
    if st.button("💬 Chat", use_container_width=True):
        st.switch_page("pages/chat.py")
    if "user" in st.session_state:
        st.divider()
        st.caption(f"Conectado como {st.session_state.user}")
        if st.button("🚪 Cerrar sesión", use_container_width=True):
            del st.session_state.user
            st.session_state.show_profile = False
            st.rerun()

with main:
    if "user" in st.session_state:
        if st.button(f"👤 Mi perfil ({st.session_state.user})", use_container_width=True):
            st.session_state.show_profile = not st.session_state.get("show_profile", False)
    else:
        if st.button("➕ Entrar / Crear mi perfil", use_container_width=True):
            st.session_state.show_profile = not st.session_state.get("show_profile", False)

    if st.session_state.get("show_profile"):
        if "user" not in st.session_state:
            tab1, tab2 = st.tabs(["Ya tengo perfil", "Crear mi perfil"])
            with tab1:
                name = st.text_input("Su nombre", key="entrar_name")
                password = st.text_input("Su clave", type="password", key="entrar_pass")
                if st.button("Entrar"):
                    res = supabase.table("perfiles").select("*").eq("name", name).eq("password", password).execute()
                    if res.data:
                        st.session_state.user = name
                        st.rerun()
                    else:
                        st.error("Nombre o clave incorrectos")
            with tab2:
                name = st.text_input("Nombre", key="crear_name")
                email = st.text_input("Email", key="crear_email", placeholder="ejemplo@correo.com")
                password = st.text_input("Clave", type="password", key="crear_pass")
                country = st.text_input("País", key="crear_country")
                native = st.selectbox("Idioma nativo", LANGUAGES, key="crear_native")
                wants_text = pedir_idiomas_con_nivel("crear")
                bio = st.text_area("Presentación: ¿qué busca?", key="crear_bio",
                                   placeholder="Ej: Busco practicar conversación en inglés los fines de semana. Puedo ayudar con español chileno.")
                if st.button("Publicar mi perfil"):
                    if name and password and wants_text and "@" in email:
                        supabase.table("perfiles").insert({
                            "name": name, "email": email, "password": password, "country": country,
                            "native_language": native,
                            "wants_to_learn": wants_text, "level": "", "bio": bio
                        }).execute()
                        st.session_state.user = name
                        st.rerun()
                    else:
                        st.error("Falta nombre, email válido, clave o idioma que quiere aprender")
        else:
            mio = supabase.table("perfiles").select("*").eq("name", st.session_state.user).execute().data
            if mio:
                mio = mio[0]
                with st.expander("✏️ Editar mi perfil"):
                    e_email = st.text_input("Email", value=mio.get("email") or "", key="edit_email")
                    e_country = st.text_input("País", value=mio.get("country") or "", key="edit_country")
                    e_native = st.selectbox("Idioma nativo", LANGUAGES,
                                            index=LANGUAGES.index(mio["native_language"]) if mio.get("native_language") in LANGUAGES else 0,
                                            key="edit_native")
                    e_wants = pedir_idiomas_con_nivel("edit")
                    e_bio = st.text_area("Presentación: ¿qué busca?", value=mio.get("bio") or "", key="edit_bio")
                    if st.button("Guardar cambios"):
                        datos = {"email": e_email, "country": e_country, "native_language": e_native, "bio": e_bio}
                        if e_wants:
                            datos["wants_to_learn"] = e_wants
                            datos["level"] = ""
                        supabase.table("perfiles").update(datos).eq("name", st.session_state.user).execute()
                        st.success("Perfil actualizado ✅")
                        st.rerun()

            st.subheader("✉️ Mi correo interno")
            try:
                inbox = supabase.table("messages").select("*").eq("recipient", st.session_state.user).order("id", desc=True).execute()
            except Exception as e:
                st.error(f"Error real: {e}")
                inbox = type("obj", (), {"data": []})()
            if not inbox.data:
                st.write("No tiene mensajes todavía.")
            for m in inbox.data:
                nuevo = "🔵 " if not m["is_read"] else ""
                with st.expander(f"{nuevo}Mensaje de {m['sender']}"):
                    st.write(m["body"])
                    if not m["is_read"]:
                        supabase.table("messages").update({"is_read": True}).eq("id", m["id"]).execute()

    st.divider()
    st.subheader("🌍 Gente buscando intercambio")

    with st.expander("🔍 Filtros de búsqueda"):
        f_native = st.selectbox("Idioma nativo", ["Todos"] + LANGUAGES)
        f_wants = st.selectbox("Quiere aprender", ["Todos"] + LANGUAGES)
        f_level = st.selectbox("Nivel", ["Todos"] + LEVELS)
        f_country = st.text_input("País (opcional)")

    profiles = supabase.table("perfiles").select("*").order("id", desc=True).execute().data
    shown = 0
    for p in profiles:
        if f_native != "Todos" and p["native_language"] != f_native:
            continue
        if f_wants != "Todos" and f_wants not in (p["wants_to_learn"] or ""):
            continue
        if f_level != "Todos" and f_level not in (p["wants_to_learn"] or "") and p.get("level") != f_level:
            continue
        if f_country and f_country.lower() not in (p["country"] or "").lower():
            continue
        shown += 1
        bio_html = f"<p>{p['bio']}</p>" if p.get("bio") else ""

        with st.container(key=f"tarjeta{p['id']}"):
            info, accion = st.columns([4, 1], vertical_alignment="center")
            with info:
                st.markdown(f"""
                <div class="card-info">
                    <h3>{p['name']} - {p['country']}</h3>
                    <span class="tag">🗣️ Nativo: {p['native_language']}</span>
                    <span class="tag green">🎯 Aprende: {p['wants_to_learn']}</span>
                    {bio_html}
                </div>
                """, unsafe_allow_html=True)
            with accion:
                if "user" in st.session_state and st.session_state.user != p["name"]:
                    if st.button("✉️ Mensaje", key=f"open{p['id']}", use_container_width=True):
                        if st.session_state.get("open_msg") == p["id"]:
                            st.session_state.open_msg = None
                        else:
                            st.session_state.open_msg = p["id"]
                        st.rerun()
                elif "user" not in st.session_state:
                    st.caption("Cree su perfil arriba para enviarle un mensaje.")

            if st.session_state.get("open_msg") == p["id"] and "user" in st.session_state and st.session_state.user != p["name"]:
                st.divider()
                body = st.text_area("Mensaje", key=f"b{p['id']}")
                if st.button("Enviar", key=f"send{p['id']}") and body:
                    try:
                        supabase.table("messages").insert({
                            "sender": st.session_state.user, "recipient": p["name"],
                            "subject": "Mensaje", "body": body, "is_read": False
                        }).execute()
                        st.session_state.open_msg = None
                        st.success("Mensaje enviado ✅")
                        if p.get("email"):
                            try:
                                enviar_aviso(p["email"], st.session_state.user)
                                st.info("Aviso enviado a su correo 📧")
                            except Exception as e:
                                st.warning(f"El mensaje se envió, pero el aviso por correo falló: {e}")
                    except Exception as e:
                        st.error(f"Error real: {e}")

    if shown == 0:
        st.info("Todavía no hay publicaciones con esos filtros. ¡Sea el primero en publicar la suya!")

# ================= FOOTER =================
st.markdown("""
<div class="footer">
    Práctica de página web 🇺🇸 · Hecho con Streamlit y Supabase
</div>
""", unsafe_allow_html=True)
