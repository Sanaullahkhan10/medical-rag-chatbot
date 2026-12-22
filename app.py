# Streamlit web page for the medical chatbot
import streamlit as st

from config import settings
from src.generation.chatbot import MedicalChatbot


@st.cache_resource(show_spinner="Loading search models, please wait...")
def load_bot():
    return MedicalChatbot()                      # load heavy models only once


def show_sidebar():
    with st.sidebar:
        st.subheader("Settings")
        choice = st.radio("Answer model", ["Online (Gemini)", "Offline (Ollama)"])
        if st.button("New chat", width="stretch"):
            st.session_state.chats = []          # forget the conversation
        st.caption("Health information from MedlinePlus.gov, "
                   "US National Library of Medicine.")
    if choice == "Offline (Ollama)":
        return "ollama"
    return "gemini"


def show_reply(reply):
    if reply["warning"]:                         # emergency message goes first
        st.error(reply["warning"])
    st.markdown(reply["answer"])
    if reply["model"] == settings.OLLAMA_MODEL:
        st.warning("Small offline model: please check this answer against the sources.")
    if reply["error"] and reply["model"] == settings.OLLAMA_MODEL:
        st.info("Online model was not reachable, so the offline model answered.")
    if reply["sources"]:
        with st.expander("Sources"):
            number = 0
            for source in reply["sources"]:      # same numbers as in the answer
                number += 1
                title = source["title"]
                if str(source["url"]).startswith("http"):
                    title = f"[{title}]({source['url']})"
                st.markdown(f"**[{number}]** {title}")
        st.caption(f"Answered by {reply['model']}")


def get_history():
    history = []
    for chat in st.session_state.chats:
        if chat["reply"]["sources"]:             # remember only real answers
            history.append({"question": chat["question"],
                            "answer": chat["reply"]["answer"]})
    return history


def main():
    st.set_page_config(page_title="Medical Assistant",
                       page_icon=":material/health_and_safety:")
    if "chats" not in st.session_state:
        st.session_state.chats = []
    provider = show_sidebar()

    st.title("Medical information assistant")
    st.caption("For learning only, not a diagnosis. In an emergency call 1122.")
    bot = load_bot()

    for chat in st.session_state.chats:          # redraw earlier messages
        with st.chat_message("user"):
            st.markdown(chat["question"])
        with st.chat_message("assistant"):
            show_reply(chat["reply"])

    question = st.chat_input("Ask a health question")
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching medical sources..."):
                reply = bot.ask(question, get_history(), provider)
            show_reply(reply)
        st.session_state.chats.append({"question": question, "reply": reply})


main()

