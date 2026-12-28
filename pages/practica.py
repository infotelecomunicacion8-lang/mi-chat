import streamlit as st
import random
from gtts import gTTS
import io

st.set_page_config(page_title="Practica Inglés", page_icon="🇺🇸", layout="wide")
st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
    padding-left: 2rem;
    padding-right: 2rem;
}
</style>
""", unsafe_allow_html=True)
st.markdown("<h1 style='font-size: 32px;'>🇺🇸 Practica Inglés - Español</h1>", unsafe_allow_html=True)
st.write("Que significa la frase")

english_sentences = {
    "I like to do things in my own way": "Me gusta hacer las cosas a mi manera",
    "Wear a coat, it is freezing outside!": "¡Ponte un abrigo, hace mucho frío afuera!",
    "You look sad, is everything ok?": "Te ves triste, ¿todo bien?",
    "I can't talk right now, I am tied up with work": "No puedo hablar ahora, estoy ocupado con el trabajo",
    "If we aren't going to win, what is the point?": "Si no vamos a ganar, ¿cuál es el punto?",
    "As far as I know, the meeting is at 5 PM": "Hasta donde yo sé, la reunión es a las 5 PM",
    "Time is up, please hand in your exams": "Se acabó el tiempo, por favor entreguen sus exámenes",
    "Don't worry about the dishes, I am on it": "No te preocupes por los platos, estoy en eso",
    "You think you can beat me? You wish!": "¿Crees que puedes vencerme? ¡Ya quisieras!",
    "I’ll stay late to finish this, do not mind me": "Me quedaré hasta tarde para terminar esto, no te preocupes por mí",
    "I dare you to jump into the pool!": "¡Te reto a que saltes a la piscina!",
    "The traffic was so bad that I lost my cool": "El tráfico estaba tan mal que perdí la calma",
    "I lost my keys and now I am in a pickle": "Perdí mis llaves y ahora estoy en un problema",
    "I didn't expect a gift, it took me by surprise": "No esperaba un regalo, eso me tomó por sorpresa",
    "You want me to quit? That is not going to happen": "¿Quieres que renuncie? Eso no va a pasar",
    "You broke up, but you are better off now": "Terminaron, pero tú estás mejor ahora",
    "Let's forget the past and start with a clean slate": "Olvidemos el pasado y empecemos con borrón y cuenta nueva",
    "Prices are high, I need to cut back on my expenses": "Los precios están altos, necesito reducir mis gastos",
    "I have an exam tomorrow, so I need to hit the books tonight": "Tengo un examen mañana, así que necesito ponerme a estudiar esta noche",
    "Are you serious or are you just pulling my leg?": "¿Hablas en serio o solo me estás tomando el pelo?",
    "I put my foot in it when I asked about his ex-girlfriend": "Metí la pata cuando pregunté por su exnovia",
    "That new car costs an arm and a leg": "Ese auto nuevo cuesta un ojo de la cara",
    "Don't worry about the test, it's going to be a piece of cake": "No te preocupes por la prueba, va a ser pan comido",
    "It’s her 50th birthday, so they pulled out all the stops": "Es su cumpleaños número 50, así que tiraron la casa por la ventana",
    "He doesn't listen, he always has his head in the clouds": "Él no escucha, siempre está en las nubes",
    "Can you lend me a hand with these boxes?": "¿Puedes echarme una mano con estas cajas?",
    "I asked him about the money, but he played dumb": "Le pregunté por el dinero, pero se hizo el sueco",
    "You hit the nail on the head with that comment": "Diste en el clavo con ese comentario",
    "We lost the files, we have to start from scratch": "Perdimos los archivos, tenemos que empezar de cero",
    "Stop talking about the weather and cut to the chase": "Deja de hablar del clima y ve al grano",
    "The job is hard, but don't throw in the towel yet": "El trabajo es difícil, pero no tires la toalla todavía",
    "I know you'll be great on stage, break a leg!": "Sé que estarás genial en el escenario, ¡mucha suerte!",
    "I hate needles, but I had to bite the bullet and get the shot": "Odio las agujas, pero tuve que armarme de valor y ponerme la inyección",
    "We are exhausted, let's call it a day": "Estamos agotados, demos por terminado el día",
    "It was a surprise party, but she spilled the beans": "Era una fiesta sorpresa, pero ella reveló el secreto",
    "The youngest dancer really stole the show": "La bailarina más joven realmente fue el centro de atención",
    "We both lost our jobs, so we are in the same boat": "Ambos perdimos nuestros empleos, así que estamos en el mismo barco",
    "I’m exhausted, I’m going to hit the sack": "Estoy agotado, me voy a dormir",
    "She told him she just wants to be friends; she friendzoned him": "Ella le dijo que solo quiere ser su amiga; lo dejó en la zona de amigos",
    "He tried to gaslight her by saying the accident never happened": "Él intentó manipularla diciendo que el accidente nunca ocurrió",
    "I passed the exam by the skin of my teeth": "Pasé el examen por un pelo",
    "Please keep me in the loop about any changes": "Por favor, mantenme al tanto de cualquier cambio",
    "Your presentation was amazing, you hit it out of the park!": "Tu presentación fue increíble, ¡lo hiciste de maravilla!",
    "I don't want to rain on your parade, but it's going to rain today": "No quiero arruinarte la fiesta, pero hoy va a llover",
    "I missed the meeting, so I'm out of the loop": "Me perdí la reunión, así que estoy desinformado",
    "I forgot your birthday, but better late than never!": "Olvidé tu cumpleaños, ¡pero más vale tarde que nunca!",
    "We have a lot to do, so let's get the ball rolling": "Tenemos mucho que hacer, así que pongamos manos a la obra",
    "I won't go to the party because I'm feeling under the weather": "No iré a la fiesta porque me siento un poco mal",
    "I saw my teacher at the beach; it's a small world!": "Vi a mi profesor en la playa; ¡el mundo es un pañuelo!",
    "Don't buy the dress yet; don't count your chickens before they hatch": "No compres el vestido todavía; no cantes victoria antes de tiempo",
    "Tell me everything, I'm all ears": "Cuéntamelo todo, soy todo oídos",
    "To make a long story short, we missed the flight": "Para no hacerte el cuento largo, perdimos el vuelo",
    "I tried golf, but it's not my cup of tea": "Probé el golf, pero no es lo mío",
    "We don't have a plan for tomorrow, let's play it by ear": "No tenemos un plan para mañana, vamos viendo sobre la marcha",
    "I'll go to the bank and the gym to kill two birds with one stone": "Iré al banco y al gimnasio para matar dos pájaros de un tiro",
    "He looks mean but he is nice; you can't judge a book by its cover": "Él parece malo pero es amable; no puedes juzgar a un libro por su portada",
    "Our vacation plans are still up in the air": "Nuestros planes de vacaciones aún están en el aire",
    "The protest began peacefully but it got out of hand": "La protesta empezó pacíficamente pero se salió de control",
    "Losing that job was a blessing in disguise because I found a better one": "Perder ese empleo fue un mal que por bien no venga porque encontré uno mejor",
    "I only see my cousins once in a blue moon": "Solo veo a mis primos muy de vez en cuando",
    "The builder tried to cut corners and the roof leaked": "El constructor intentó hacer las cosas rápido y mal y el techo tuvo goteras",
    "I'm on the fence about buying the new iPhone": "Estoy indeciso sobre si comprar el nuevo iPhone",
    "Working from home gives me the best of both worlds": "Trabajar desde casa me da lo mejor de ambos mundos",
    "He told a joke to break the ice at the meeting": "Él dijo un chiste para romper el hielo en la reunión",
    "If you think I stole your pen, you're barking up the wrong tree": "Si crees que robé tu pluma, estás equivocado de medio a medio",
    "When will the economy improve? Your guess is as good as mine": "¿Cuándo mejorará la economía? Sé tanto como tú",
    "I had to burn the midnight oil to finish the report": "Tuve que quedarme trabajando hasta muy tarde para terminar el reporte",
    "The news says it's the best movie ever, but take it with a grain of salt": "Las noticias dicen que es la mejor película de la historia, pero tómalo con pinzas",
    "The prototype failed, so it's back to the drawing board": "El prototipo falló, así que a volver a empezar desde cero",
    "I can tolerate the noise, but the mess is the last straw": "Puedo tolerar el ruido, pero el desorden es la gota que colmó el vaso",
    "For me, studying languages is a leisure activity": "Para mí, estudiar idiomas es una actividad recreativa",
    "We were not offered anything to drink": "No nos ofrecieron nada de beber",
    "I do not like gossip, so please keep it to yourself": "No me gusta el chisme, asi que por favor guárdatelo",
    "I should not drive because my turn signal is broken": "No debo conducir porque mi intermitente está roto",
    "I introduce myself to Ms. Smith and shook her hand": "Me presenté a la Srta. Smith y le di la mano",
    "Help yourself to coffee while you sit and enjoy the view": "Sírvete café mientras te sientas y disfrutas la vista",
    "We made ourselves tea": "Nos hicimos té",
    "Tom muted himself again": "Tom se silenció otra vez",
    "Now he can not see himself either": "Ahora él tampoco puede verse",
    "I do not want you to compare yourself to others": "No quiero que te compares con los demás",
    "I hope I do not get myself fired": "Espero no hacer que me despidan",
    "The moon will be really bright tonight": "La luna estará realmente brillante esta noche",
    "The game is for all ages, isn´t it": "El juego es para todas las edades, ¿verdad?",
    "What difficulties did you experience in school?": "¿Que dificultades experimentaste en la escuela?",
}

if "current_english" not in st.session_state:
    st.session_state.current_english = random.choice(list(english_sentences.keys()))
    st.session_state.show_answer = False

english_phrase = st.session_state.current_english
spanish_phrase = english_sentences[english_phrase]

st.markdown("### En inglés:")
st.markdown(f"### {english_phrase}")

tts = gTTS(text=english_phrase, lang='en')
sonido = io.BytesIO()
tts.write_to_fp(sonido)
st.audio(sonido, format='audio/mp3')

if not st.session_state.show_answer:
    if st.button("Mostrar respuesta", use_container_width=True):
        st.session_state.show_answer = True
        st.rerun()
else:
    st.markdown("### En español:")
    st.success(f"### {spanish_phrase}")
    if st.button("Siguiente frase", use_container_width=True):
        st.session_state.current_english = random.choice(list(english_sentences.keys()))
        st.session_state.show_answer = False
        st.rerun()

st.page_link("app.py", label="⬅️ Volver a Inicio")
st.page_link("pages/chatbot.py", label="Ir al Chatbot 🤖")
