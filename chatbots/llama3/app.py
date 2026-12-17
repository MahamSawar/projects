import streamlit as st
import os
from together import Together

client = Together(api_key="{{Your API key here}}")
# Check for API key

if client is None:
    st.warning("API key not found.")
    st.stop()
    
st.title("Chat with Llama 3")

# Parameters
with st.sidebar:
    st.subheader("Parameters")
    temp = st.slider("Temperature", min_value = 0.0, max_value=1.0, value = 0.7)
    p = st.slider("Top_p", min_value = 0.0, max_value=1.0, value = 0.7)
    k = st.slider("Top_k", min_value = 1, max_value=100, value = 50)
    tokens = st.slider("Max tokens", min_value = 1, max_value=8192, value = 512)
    repeat_penalty = st.slider("Repetition penalty", min_value = 1.0, max_value=2.0, value = 1.0)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
# Chat section
prompt = st.chat_input("Ask Llama 3 anything...")

if prompt:
    
    #Saving the newly asked prompt in session_state
    st.session_state.messages.append({"role": "user", "content": prompt})

    #Loading all the previous conversation in payload for context
    messages_payload = [{"role": msg["role"], "content": msg["content"]} for msg in st.session_state.messages]

    response = client.chat.completions.create(
        model="meta-llama/Llama-3-70b-chat-hf",
        messages=messages_payload,
        temperature = temp,
            top_p = p,
            top_k = k,
            repetition_penalty = repeat_penalty,
            max_tokens = tokens,
        )       
    response_content = response.choices[0].message.content

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        st.write(response_content)
    #Saving the newly generated response in session_state
    st.session_state.messages.append({"role": "assistant", "content": response_content})

