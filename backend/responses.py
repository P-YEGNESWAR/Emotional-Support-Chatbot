import textwrap

from config import OPENAI_API_KEY


CRISIS_KEYWORDS = {
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "hurt myself",
    "want to die",
    "can not go on",
    "panic attack",
    "abuse",
}


RULE_BASED_RESPONSES = {
    "happy": [
        "That makes me smile for you. Stay in that good moment for a second and tell me what helped today feel brighter.",
        "I am really glad to hear that. Want to tell me the best part so we can celebrate it together?",
    ],
    "sad": [
        "I am here with you, friend. You do not have to carry all of that by yourself right now.",
        "That sounds really heavy. We can take it one small piece at a time if you want.",
    ],
    "angry": [
        "I can feel the frustration in that. Let us slow the moment down together and name what hit you hardest.",
        "That sounds seriously upsetting. If you want, we can untangle it step by step without rushing.",
    ],
    "neutral": [
        "I am right here and listening. Tell me a little more about what today has felt like for you.",
        "Thanks for telling me that. What feels biggest on your mind right now?",
    ],
}


def is_crisis_message(text):
    lowered = text.lower()
    return any(keyword in lowered for keyword in CRISIS_KEYWORDS)


def crisis_response():
    return textwrap.dedent(
        """
        I am really sorry you are going through this. I am not a crisis service, but you deserve immediate real-world support right now.
        Please contact a trusted friend, family member, local emergency service, or a crisis helpline in your area as soon as possible.
        If you feel you may act on these thoughts or are in immediate danger, call emergency services right now.
        """
    ).strip()


def build_rule_based_reply(emotion):
    responses = RULE_BASED_RESPONSES.get(emotion, RULE_BASED_RESPONSES["neutral"])
    return responses[0]


def build_openai_reply(message, emotion):
    if not OPENAI_API_KEY:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        completion = client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {
                    "role": "system",
                    "content": (
                        "You are a warm emotional support friend inside a website. "
                        "Be empathetic, calm, gentle, and encouraging. "
                        "Sound like a caring friend, not a formal assistant. "
                        "Do not claim to be a licensed therapist. "
                        f"The detected user emotion is {emotion}. "
                        "Keep responses concise, warm, practical, and human."
                    ),
                },
                {"role": "user", "content": message},
            ],
        )
        return completion.output_text.strip()
    except Exception:
        return None


def generate_reply(message, emotion):
    if is_crisis_message(message):
        return crisis_response()

    ai_reply = build_openai_reply(message, emotion)
    if ai_reply:
        return ai_reply
    return build_rule_based_reply(emotion)
