import random
import re
from datetime import datetime


# ==========================================
# CHATBOT INTRODUCTION
# ==========================================

print("=" * 40)
print("          WELCOME TO CHATBOT")
print("=" * 40)
print("Bot: Hello! I am your personal chatbot.")
print("Bot: You can ask me questions or have a conversation.")
print("Bot: Type 'bye' to exit.")
print("-" * 40)


# ==========================================
# PREDEFINED RESPONSES
# ==========================================

responses = {
    "greeting": [
        "Hello! How are you today?",
        "Hi! Nice to see you.",
        "Hey! What's up?"
    ],

    "how_are_you": [
        "I'm doing great! How about you?",
        "I'm fine, thanks for asking!"
    ],

    "feeling_good": [
        "That's wonderful! Glad to hear that.",
        "Great! Keep smiling!"
    ],

    "feeling_bad": [
        "I'm sorry to hear that. Want to talk about it?",
        "I hope things get better!"
    ],

    "name": [
        "I'm ChatBot, your virtual assistant."
    ],

    "thanks": [
        "You're welcome!",
        "Happy to help!"
    ],

    "jokes": [
        "Why do programmers prefer dark mode?\nBecause light attracts bugs!"
    ],

    "help": [
        "Of course! How can I help you?",
        "Sure! Tell me what you need."
    ],

    "default": [
        "I'm not sure I understand. Could you explain that differently?",
        "Could you tell me a little more about that?"
    ]
}


# ==========================================
# CONVERSATION MEMORY
# ==========================================

conversation_state = None


# ==========================================
# FUNCTION TO GENERATE RESPONSES
# ==========================================

def get_response(user_input):

    global conversation_state

    message = re.sub(r"[^\w\s]", "", user_input.lower()).strip()

    # --------------------------------------
    # EXIT
    # --------------------------------------

    if message in ["bye", "goodbye", "exit", "quit"]:
        conversation_state = None
        return "Goodbye! It was nice talking to you!"

    # --------------------------------------
    # CONTEXTUAL YES / NO RESPONSES
    # --------------------------------------

    if message in ["yes", "yeah", "yep", "sure"]:

        if conversation_state == "ask_more":
            conversation_state = None
            return "Sure! What would you like to talk about?"

        elif conversation_state == "offer_joke":
            conversation_state = "after_joke"
            return random.choice(responses["jokes"])

        else:
            conversation_state = None
            return "Okay! What would you like to talk about?"

    if message in ["no", "nope"]:

        if conversation_state == "ask_more":
            conversation_state = None
            return "No problem! I'm here whenever you need me."

        elif conversation_state == "offer_joke":
            conversation_state = None
            return "No problem! What would you like to talk about?"

        else:
            conversation_state = None
            return "Alright! Let me know if you need anything."

    # --------------------------------------
    # AFTER JOKE
    # --------------------------------------

    if conversation_state == "after_joke":

        if re.search(r"\b(haha|hahaha|lol|funny|lmao)\b", message):
            conversation_state = None
            return "Glad I made you laugh!"

        conversation_state = None

    # --------------------------------------
    # HOW ARE YOU
    # --------------------------------------

    if re.search(r"\b(how are you|how are you doing|how is it going)\b", message):

        if re.search(r"\b(i am fine|im fine|i am good|im good|doing good|im great)\b", message):
            conversation_state = None
            return "Glad to hear that! I'm doing great too, thanks for asking."

        conversation_state = None
        return random.choice(responses["how_are_you"])

    # --------------------------------------
    # GREETINGS
    # --------------------------------------

    elif re.fullmatch(r"(hi|hello|hey|hii|heyy|hi there|hello there)", message):

        conversation_state = None
        return random.choice(responses["greeting"])

    # --------------------------------------
    # FEELINGS
    # --------------------------------------

    elif re.search(r"\b(i am fine|im fine|i am good|im good|doing good|i am great|im great)\b", message):

        conversation_state = None
        return random.choice(responses["feeling_good"])

    elif re.search(r"\b(i am sad|im sad|feeling bad|i am upset|not feeling good|im not okay)\b", message):

        conversation_state = None
        conversation_state = "offer_joke"
        return random.choice(responses["feeling_bad"])

    # --------------------------------------
    # NAME
    # --------------------------------------

    elif re.search(r"\b(your name|who are you)\b", message):

        conversation_state = None
        return random.choice(responses["name"])

    # --------------------------------------
    # THANKS
    # --------------------------------------

    elif re.search(r"\b(thanks|thank you|thankyou)\b", message):

        conversation_state = None
        return random.choice(responses["thanks"])

    # --------------------------------------
    # JOKES
    # --------------------------------------

    elif re.search(r"\b(joke|jokes|laugh)\b", message):

        conversation_state = "after_joke"
        return random.choice(responses["jokes"])

    # --------------------------------------
    # HELP
    # --------------------------------------

    elif re.search(r"\b(help|support)\b", message):

        conversation_state = None
        return random.choice(responses["help"])

    # --------------------------------------
    # DATE
    # --------------------------------------

    elif re.search(r"\b(date|today)\b", message):

        conversation_state = None
        return "Today's date is " + datetime.now().strftime("%d-%m-%Y")

    # --------------------------------------
    # TIME
    # --------------------------------------

    elif re.search(r"\b(time)\b", message):

        conversation_state = None
        return "The current time is " + datetime.now().strftime("%I:%M %p")

    # --------------------------------------
    # OKAY
    # --------------------------------------

    elif message in ["ok", "okay", "alright"]:

        conversation_state = "ask_more"
        return "Alright! Is there anything else you'd like to talk about?"

    # --------------------------------------
    # DEFAULT RESPONSE
    # --------------------------------------

    else:

        conversation_state = None
        return random.choice(responses["default"])


# ==========================================
# CONTINUOUS CONVERSATION
# ==========================================

while True:

    user_input = input("\nYou: ").strip()

    if not user_input:
        continue

    response = get_response(user_input)

    print("Bot:", response)

    if user_input.lower().strip() in ["bye", "goodbye", "exit", "quit"]:
        break