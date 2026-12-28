import streamlit as st

st.title("Practicar Inglés 🇺🇸")
st.write("Aquí vamos a practicar inglés")



col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("🇺🇸 Ir a Practicar", use_container_width=True):
        st.switch_page("pages/practica.py")

    if st.button("🤖 Ir al Chatbot", use_container_width=True):
        st.switch_page("pages/chatbot.py")

    if st.button("🤖 Ir al Chat", use_container_width=True):
        st.switch_page("pages/chat.py")
