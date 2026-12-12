import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Tu es un assistant de révision pour étudiants. Réponds uniquement en français et de manière concise.",
)

st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    messages_to_send = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.msgs

    with st.spinner("Réflexion..."):
        try:
            r = requests.post(
                f"{OLLAMA}/api/chat",
                json={"model": MODEL, "messages": messages_to_send, "stream": False},
                timeout=300,
            )
            if r.status_code == 404:
                st.error(f"Modèle '{MODEL}' introuvable. Lancez : docker compose exec ollama ollama pull {MODEL}")
                st.session_state.msgs.pop()
            elif r.status_code != 200:
                st.error(f"Erreur du serveur Ollama (code {r.status_code}) : {r.text}")
                st.session_state.msgs.pop()
            else:
                answer = r.json()["message"]["content"]
                st.session_state.msgs.append({"role": "assistant", "content": answer})
                st.chat_message("assistant").write(answer)
        except requests.exceptions.ConnectionError:
            st.error("Impossible de joindre Ollama. Vérifiez que le conteneur est démarré (docker compose up -d).")
            st.session_state.msgs.pop()
        except requests.exceptions.Timeout:
            st.error("Le délai d'attente a expiré pendant la génération de la réponse.")
            st.session_state.msgs.pop()
        except Exception as e:
            st.error(f"Une erreur inattendue est survenue : {e}")
            st.session_state.msgs.pop()
