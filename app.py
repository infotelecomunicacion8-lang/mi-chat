import streamlit as st
from supabase import create_client

SUPABASE_URL = "TU_URL"
SUPABASE_KEY = "TU_KEY_ANON"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

LANGUAGES = ["Español", "Inglés", "Portugués", "Francés", "Alemán", "Italiano",
             "Chino mandarín", "Japonés", "Coreano", "Ruso", "Árabe", "Hindi",
             "Neerlandés", "Polaco", "Turco", "Sueco", "Noruego", "Danés",
             "Finés", "Griego", "Checo", "Rumano", "Ucraniano", "Vietnamita",
             "Tailandés", "Indonesio", "Persa", "Hebreo", "Catalán", "Quechua"]
LEVELS = ["Principiante", "Intermedio", "Avanzado"]

st.title("Práctica de página web 🇺🇸")
st.write("Aquí se viene a webear")

# --- BOTÓN DE PERFIL: cambia según si ya entró o no ---
if "user" in st.session_state:
    if st.button(f"👤 Mi perfil ({st.session_state.user})", use_container_width=True):
        st.session_state.show_profile = not st.session_state.get("show_profile", False)
else:
    if st.button("➕ Crear mi perfil / Entrar", use_container_width=True):
        st.session_state.show_profile = not st.session_state.get("show_profile", False)

if st.session_state.get("show_profile"):
    if "user" not in st.session_state:
        tab1, tab2 = st.tabs(["Crear mi perfil", "Ya tengo perfil"])
        with tab1:
            name = st.text_input("Nombre")
            password = st.text_input("Clave", type="password")
            country = st.text_input("País")
            native = st.selectbox("Idioma nativo", LANGUAGES)
            wants = st.multiselect("Quiero aprender", LANGUAGES)
            level = st.selectbox("Mi nivel", LEVELS)
            if st.button("Publicar mi perfil"):
                if name and password and wants:
                    supabase.table("perfiles").insert({
                        "name": name, "password": password, "country": country,
                        "native_language": native,
                        "wants_to_learn": ", ".join(wants), "level": level
                    }).execute()
                    st.session_state.user = name
                    st.rerun()
                else:
                    st.error("Falta nombre, clave o idioma que quiere aprender")
        with tab2:
            name = st.text_input("Su nombre")
            password = st.text_input("Su clave", type="password")
            if st.button("Entrar"):
                res = supabase.table("perfiles").select("*").eq("name", name).eq("password", password).execute()
                if res.data:
                    st.session_state.user = name
                    st.rerun()
                else:
                    st.error("Nombre o clave incorrectos")
    else:
        st.subheader("✉️ Mi correo interno")
        inbox = supabase.table("messages").select("*").eq("recipient", st.session_state.user).order("id", desc=True).execute()
        if not inbox.data:
            st.write("No tiene mensajes todavía.")
        for m in inbox.data:
            nuevo = "🔵 " if not m["is_read"] else ""
            with st.expander(f"{nuevo}{m['subject']} — de {m['sender']}"):
                st.write(m["body"])
                if not m["is_read"]:
                    supabase.table("messages").update({"is_read": True}).eq("id", m["id"]).execute()
        if st.button("Cerrar sesión"):
            del st.session_state.user
            st.rerun()

st.divider()
st.subheader("🌍 Gente buscando intercambio")

# --- FILTROS DESPLEGABLES ---
with st.expander("🔍 Filtros de búsqueda"):
    f_native = st.selectbox("Idioma nativo", ["Todos"] + LANGUAGES)
    f_wants = st.selectbox("Quiere aprender", ["Todos"] + LANGUAGES)
    f_level = st.selectbox("Nivel", ["Todos"] + LEVELS)
    f_country = st.text_input("País (opcional)")

# --- PUBLICACIONES ---
profiles = supabase.table("perfiles").select("*").order("id", desc=True).execute().data
shown = 0
for p in profiles:
    if f_native != "Todos" and p["native_language"] != f_native:
        continue
    if f_wants != "Todos" and f_wants not in (p["wants_to_learn"] or ""):
        continue
    if f_level != "Todos" and p["level"] != f_level:
        continue
    if f_country and f_country.lower() not in (p["country"] or "").lower():
        continue
    shown += 1
    with st.container(border=True):
        st.markdown(f"### {p['name']} — {p['country']}")
        st.write(f"🗣️ Nativo: **{p['native_language']}** · Quiere aprender: **{p['wants_to_learn']}** · Nivel: {p['level']}")
        if "user" in st.session_state and st.session_state.user != p["name"]:
            with st.expander(f"✉️ Enviar mensaje a {p['name']}"):
                subject = st.text_input("Asunto", key=f"s{p['id']}")
                body = st.text_area("Mensaje", key=f"b{p['id']}")
                if st.button("Enviar", key=f"send{p['id']}") and body:
                    supabase.table("messages").insert({
                        "sender": st.session_state.user, "recipient": p["name"],
                        "subject": subject, "body": body, "is_read": False
                    }).execute()
                    st.success("Mensaje enviado ✅")
        elif "user" not in st.session_state:
            st.caption("Cree su perfil arriba para poder enviarle un mensaje.")

if shown == 0:
    st.info("Todavía no hay publicaciones con esos filtros. ¡Sea el primero en publicar la suya!")

st.divider()

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("🇺🇸 Ir a Practicar", use_container_width=True):
        st.switch_page("pages/practica.py")

with col2:
    if st.button("🤖 Ir al Chatbot", use_container_width=True):
        st.switch_page("pages/chatbot.py")

with col3:
    if st.button("🤖 Ir al Chat", use_container_width=True):
        st.switch_page("pages/chat.py")
