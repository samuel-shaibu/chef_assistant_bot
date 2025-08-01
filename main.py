import streamlit as st
import os
import re
from groq import Groq

# Your Groq API Key
GROQ_API_KEY = ""

# Initialize Groq client
@st.cache_resource
def init_groq_client():
    return Groq(api_key=GROQ_API_KEY)

# Yoruba and Igbo Dish Knowledge Base
FOOD_KNOWLEDGE_BASE = {
    "soups": {
        "keywords": ["egusi", "ogbono", "oha", "ofe", "afang", "edikang", "nsala", "banga", "onugbu"],
        "info": "These are popular Nigerian soups, especially among the Yoruba and Igbo people. They are often served with swallows like pounded yam or amala."
    },
    "swallows": {
        "keywords": ["amala", "eba", "fufu", "semo", "pounded yam", "starch"],
        "info": "Swallows are staple carbohydrate dishes used to eat soups. They are made by boiling and pounding yam, cassava, or flour-based ingredients."
    },
    "rice_dishes": {
        "keywords": ["jollof", "fried rice", "ofada", "rice and stew", "coconut rice"],
        "info": "Rice dishes are very common and enjoyed across Nigeria. Ofada rice is popular among the Yoruba, often served with spicy sauce."
    },
    "snacks": {
        "keywords": ["moin moin", "akara", "puff puff", "buns", "plantain", "yam", "boiled eggs"],
        "info": "Nigerian snacks like Akara and Moin Moin are rich in protein and typically eaten for breakfast or as side dishes."
    },
    "ingredients": {
        "keywords": ["crayfish", "palm oil", "stockfish", "ugu", "ogiri", "seasoning", "pepper"],
        "info": "Understanding Nigerian ingredients helps you cook local dishes properly. For example, palm oil and crayfish are key in soups."
    },
    "combos": {
        "keywords": ["what can I cook with", "suggest", "ideas", "recipe with", "combine"],
        "info": "You can make amazing meals with local ingredients like yam, plantain, vegetables, and fish."
    }
}

class KitchenChefBot:
    def _init_(self):
        self.groq_client = init_groq_client()
        self.conversation_history = []

    def categorize_question(self, message: str) -> str:
        """Categorize based on keywords"""
        message = message.lower()
        for cat, info in FOOD_KNOWLEDGE_BASE.items():
            for kw in info["keywords"]:
                if kw in message:
                    return cat
        return "general"

    def generate_prompt(self, category: str) -> str:
        """Contextual system prompt for food bot"""
        base = """You are a friendly, culturally-aware Nigerian kitchen assistant focused on Yoruba and Igbo dishes.

RULES:
- Give step-by-step recipes when asked about cooking
- Suggest combinations of ingredients
- Be helpful, accurate, and fun
- Use local food names, but explain them briefly

RESTRICTIONS:
- Do NOT include non-African dishes
- Only focus on known Nigerian recipes
- Prefer local ingredients (no bacon, broccoli, etc.)

RESPONSE STYLE:
- Always start with the name of the dish
- Include cooking steps, estimated time, and what it pairs with
- For multiple options, list them clearly
"""

        if category in FOOD_KNOWLEDGE_BASE:
            base += f"\nCONTEXT: The question relates to {category}. {FOOD_KNOWLEDGE_BASE[category]['info']}"

        return base

    def get_response(self, user_input: str) -> str:
        category = self.categorize_question(user_input)
        prompt = self.generate_prompt(category)

        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_input}
        ]

        if self.conversation_history:
            messages = [messages[0]] + self.conversation_history[-6:] + [messages[1]]

        try:
            response = self.groq_client.chat.completions.create(
                model="llama3-8b-8192",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            reply = response.choices[0].message.content
            self.conversation_history.extend([
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": reply}
            ])
            return reply
        except Exception as e:
            return "I’m having trouble fetching your response. Try again later."

# Streamlit App
def main():
    st.set_page_config(page_title="ChefBot 🍲", layout="wide")
    st.title("👨🏽‍🍳 Smart Kitchen Assistant")

    if 'chefbot' not in st.session_state:
        st.session_state.chefbot = KitchenChefBot()
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    st.markdown("Ask me how to cook any Yoruba or Igbo food, or get recipe suggestions 👇")

    if prompt := st.chat_input("E.g. How do I prepare Oha soup?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.spinner("Cooking up something delicious..."):
            reply = st.session_state.chefbot.get_response(prompt)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"🧑🏽‍🍳 You: {msg['content']}")
        else:
            st.markdown(f"🤖 ChefBot: {msg['content']}")

if _name_ == "_main_":
    main()
