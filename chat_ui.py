import streamlit as st
import requests
import time

st.set_page_config(page_title="ArogyaAI Chatbot", page_icon="💬", layout="centered")

# --- Header Bar (WhatsApp Style) ---
st.markdown("""
    <div style='background-color: #075E54; padding: 10px; display: flex; align-items: center;'>
        <img src='https://www.vhv.rs/dpng/d/430-4306219_physician-doctor-of-medicine-computer-icons-health-hd.png' style='border-radius: 50%; width: 40px; height: 40px; margin-right: 10px;'>
        <h3 style='color: white; margin: 0;'>ArogyaAI</h3>
    </div>
""", unsafe_allow_html=True)

# --- Custom CSS for WhatsApp Look ---
st.markdown("""
    <style>
    .stApp {
        background-color: #e5ddd5;
    }
    .chat-bubble {
        max-width: 70%;
        padding: 10px 14px;
        margin: 6px;
        border-radius: 12px;
        display: inline-block;
        font-size: 16px;
        line-height: 1.4;
        word-wrap: break-word;
    }
    .user-bubble {
        background-color: #dcf8c6;
        color: black;
        text-align: right;
        float: right;
        clear: both;
    }
    .bot-bubble {
        background-color: white;
        color: black;
        text-align: left;
        float: left;
        clear: both;
    }
    .typing-bubble {
        background-color: white;
        color: grey;
        font-style: italic;
        text-align: left;
        float: left;
        clear: both;
    }
    </style>
""", unsafe_allow_html=True)

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "step" not in st.session_state:
    st.session_state.step = "greeting"
if "user_info" not in st.session_state:
    st.session_state.user_info = {"name": None, "age": None, "pincode": None}
if "request_type" not in st.session_state:
    st.session_state.request_type = None

# --- Function to add messages ---
def add_message(role, content):
    st.session_state.messages.append({"role": role, "content": content})

# --- Display chat history ---
for msg in st.session_state.messages:
    bubble_class = "user-bubble" if msg["role"] == "user" else "bot-bubble"
    st.markdown(f"<div class='chat-bubble {bubble_class}'>{msg['content']}</div>", unsafe_allow_html=True)

# --- Chat input ---
if user_input := st.chat_input("Type your message..."):
    add_message("user", user_input)
    st.markdown(f"<div class='chat-bubble user-bubble'>{user_input}</div>", unsafe_allow_html=True)

    # Show typing indicator first
    typing_placeholder = st.empty()
    typing_placeholder.markdown("<div class='chat-bubble typing-bubble'>ArogyaAI is typing...</div>", unsafe_allow_html=True)
    time.sleep(1.5)  # Simulate thinking

    # Conversation flow
    if st.session_state.step == "greeting":
        reply = "👋 Namaste! I am ArogyaAI, your health companion.\nI can help with 💉 vaccine reminders and ⚠️ outbreak alerts.\nWhat would you like to know?"
        st.session_state.step = "ask_request"

    elif st.session_state.step == "ask_request":
        if "vaccine" in user_input.lower():
            st.session_state.request_type = "vaccine"
            reply = "Great! Please tell me your *name*."
            st.session_state.step = "ask_name"
        elif "outbreak" in user_input.lower() or "alert" in user_input.lower():
            st.session_state.request_type = "outbreak"
            reply = "Okay! Please tell me your *name*."
            st.session_state.step = "ask_name"
        else:
            reply = "I can help with vaccines or outbreak alerts. Please type 'vaccine' or 'outbreak'."

    elif st.session_state.step == "ask_name":
        st.session_state.user_info["name"] = user_input
        reply = f"Thanks {user_input}! Please enter your *age*."
        st.session_state.step = "ask_age"

    elif st.session_state.step == "ask_age":
        st.session_state.user_info["age"] = user_input
        reply = "Got it 👍. Now please enter your *PIN code*."
        st.session_state.step = "ask_pincode"

    elif st.session_state.step == "ask_pincode":
        st.session_state.user_info["pincode"] = user_input
        user_info = st.session_state.user_info
        request_type = st.session_state.request_type

        if request_type == "vaccine":
            age_group = "0-1 year" if int(user_info["age"]) <= 1 else "1-2 years"
            res = requests.get(f"http://127.0.0.1:8000/vaccine-reminder?age_group={age_group}")
            data = res.json()['reminder']
            if isinstance(data, list):
                formatted = ", ".join([f"{item['vaccine_name']} ({item['dose']})" for item in data])
                reply = f"💉 {user_info['name']}, vaccines due for age {user_info['age']} year(s): {formatted}"
            else:
                reply = f"✅ Good news {user_info['name']}! No vaccines due right now."

        elif request_type == "outbreak":
            res = requests.get(f"http://127.0.0.1:8000/outbreak-alert?pincode={user_info['pincode']}")
            data = res.json()['alert']
            if isinstance(data, list):
                formatted = "\n".join([f"🦠{item['disease']}: {item['alert_message']}" for item in data])
                reply = f"⚠️ {user_info['name']}, outbreak alerts for {user_info['pincode']}: \n{formatted}"
            else:
                reply = f"✅ Good news {user_info['name']}! {data}"

        st.session_state.step = "greeting"
        st.session_state.user_info = {"name": None, "age": None, "pincode": None}
        st.session_state.request_type = None

    else:
        reply = "🤖 I can help with vaccines or outbreaks. Please type your query again."

    typing_placeholder.empty()  # Remove typing indicator
    add_message("bot", reply)
    st.markdown(f"<div class='chat-bubble bot-bubble'>{reply}</div>", unsafe_allow_html=True)
