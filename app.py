import streamlit as st
import requests
import json

# ----------------------------------------------------
# 1. GROQ API KEY CONFIGURATION
# ----------------------------------------------------
# TODO: Jo gsk_... waali key aapne copy ki h, use niche paste karein
GROQ_API_KEY = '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'

# ----------------------------------------------------
# 2. PRODUCT DATABASE & SYSTEM PROMPT
# ----------------------------------------------------
PRODUCT_CATALOG = """
1. NeoBuds Pro Wireless Earphones - Price: ₹3,499 | Features: 30 hours battery, Active Noise Cancellation, Gaming low-latency mode.
2. Titan Fit Smartwatch - Price: ₹1,999 | Features: SpO2 & Heart Rate Monitor, 1.8-inch HD Display, 10 Days Battery Life.
3. PowerMax 10k Powerbank - Price: ₹999 | Features: 10000mAh, 18W Fast charging, dual USB output.
"""

SYSTEM_INSTRUCTION = f"""
You are an expert, friendly, and smart AI Sales Representative for an electronics shop.
Your goal is to converse with the customer, understand what they need, and suggest the best product from the catalog.

Rules:
- Speak in a friendly, conversational tone. Mix Hindi and English (Hinglish) naturally since the customer is from India.
- Always stick to the product catalog provided below. Do not invent products.
- When the user decides to buy, enthusiastically give them a fake purchase link like '[Click Here to Buy](#)'.
- Keep responses concise and engaging.

Product Catalog:
{PRODUCT_CATALOG}
"""

# ----------------------------------------------------
# 3. STREAMLIT INTERFACE SETUP
# ----------------------------------------------------
st.set_page_config(page_title="AI Sales Bot", page_icon="🛍️", layout="centered")

with st.sidebar:
    st.header("📦 Live Product Catalog")
    st.info("Judges can see what inventory the AI salesman is selling from:")
    st.text(PRODUCT_CATALOG)

st.title("🛍️ Smart AI Sales Representative")
st.write("Welcome to the next-gen AI shopping assistant. Ask me anything about our gadgets!")

# Chat History Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

# Purani chat screen par dikhana
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------------------------------------------
# 4. DIRECT HTTP API CALL FUNCTION (Using Meta Llama 3)
# ----------------------------------------------------
def get_groq_response(user_input, history):
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Context/Messages Build-up
    messages = [{"role": "system", "content": SYSTEM_INSTRUCTION}]
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_input})
    
    payload = {
        "model": "llama-3.1-8b-instant", # Super fast and smart open-source model
        "messages": messages,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response_json = response.json()
        
        if 'choices' in response_json:
            return response_json['choices'][0]['message']['content']
        elif 'error' in response_json:
            return f"Groq Error: {response_json['error']['message']}"
        else:
            return "Sorry, I am facing some connection issues. Please try again."
    except Exception as e:
        return f"Network Error: {str(e)}"

# ----------------------------------------------------
# 5. USER INPUT & BOT RESPONSE
# ----------------------------------------------------
if user_chat := st.chat_input("Ask something (e.g., Mujhe ek accha powerbank chahiye...)"):
    st.session_state.messages.append({"role": "user", "content": user_chat})
    with st.chat_message("user"):
        st.markdown(user_chat)

    with st.chat_message("assistant"):
        with st.spinner("Typing..."):
            bot_response = get_groq_response(user_chat, st.session_state.messages[:-1])
            st.markdown(bot_response)
            st.session_state.messages.append({"role": "assistant", "content": bot_response})