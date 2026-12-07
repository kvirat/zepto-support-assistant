from pathlib import Path
import streamlit as st
from support_assistant.src.search import RagSearch

BASE_DIR = Path(__file__).resolve().parent


@st.cache_resource
def get_assistant():
    return RagSearch(persist_dir=str(BASE_DIR / "faiss_store"))


st.set_page_config(page_title="Zepto Support Assistant", page_icon="💬")
st.title("Zepto Support Assistant")
st.caption("Ask a question about Zepto policies.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("What would you like to know?"):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Looking up the answer..."):
            try:
                answer, sources = get_assistant().search_with_sources(prompt)
            except Exception as error:
                st.exception(error)
            else:
                displayed_answer = answer
                if sources:
                    displayed_answer += "\n\n**Sources:** " + ", ".join(
                        f"`{source}`" for source in sources
                    )
                st.markdown(displayed_answer)
                st.session_state.messages.append(
                    {"role": "assistant", "content": displayed_answer}
                )