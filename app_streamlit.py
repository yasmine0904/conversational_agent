import streamlit as st
import uuid
from main import get_cowboy_agent


# --- Streamlit Page Configuration ---
st.set_page_config(page_title="Cowboy AI Multi-Session", page_icon="🤠", layout="centered")
st.title("🤠 Cowboy Multi-Session Chatbot")

# --- Sidebar pour la gestion dynamique des sessions ---
with st.sidebar:
    st.header("🤠 Saloon Sessions")

    # Générer un ID de session aléatoire unique si absent du state
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = f"cowboy_session_{str(uuid.uuid4())[:8]}"

    st.info(f"**Session active :**\n`{st.session_state.current_session_id}`")

    # Bouton pour créer une nouvelle session indépendante
    if st.button("✨ Start New Chat Session"):
        st.session_state.current_session_id = f"cowboy_session_{str(uuid.uuid4())[:8]}"
        # Nettoyage de l'état précédent pour forcer le rechargement de l'agent
        if "agent" in st.session_state:
            del st.session_state.agent
        st.session_state.messages = [{
            "role": "assistant",
            "content": "Heehaaw! A new face in the saloon! What can I fetch from the vault or the skies for ya? 🤠"
        }]
        st.rerun()

# --- Initialisation / Reconstruction de l'Agent selon la session active ---
# On rebuild l'agent si : (1) il n'existe pas encore, ou (2) le session_id actif a changé
# depuis la dernière construction. Ça garantit aussi que tout changement de code dans
# main.py / *_tools.py est repris sans avoir à cliquer sur "New Chat Session".
if (
    "agent" not in st.session_state
    or st.session_state.get("agent_session_id") != st.session_state.current_session_id
):
    st.session_state.agent = get_cowboy_agent(session_id=st.session_state.current_session_id)
    st.session_state.agent_session_id = st.session_state.current_session_id

# --- Initialisation de l'historique d'interface de discussion ---
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Heehaaw, partner! Ask me anything about world geography or the weather! 100% locally powered! 🤠"
    }]

# --- Affichage de l'historique des messages ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Gestion des entrées utilisateur ---
if user_query := st.chat_input("From the database what is the content of id 11?"):
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Wrangling tools and logs..."):
            # Exécution via l'agent
            run_response = st.session_state.agent.run(user_query)
            agent_reply = run_response.content
            response_placeholder.markdown(agent_reply)

    st.session_state.messages.append({"role": "assistant", "content": agent_reply})