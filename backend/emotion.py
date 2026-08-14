try:
    from textblob import TextBlob
except ImportError:  # pragma: no cover - fallback keeps the app runnable without optional dependency
    TextBlob = None


ANGRY_KEYWORDS = {
    "angry",
    "mad",
    "furious",
    "hate",
    "annoyed",
    "irritated",
    "frustrated",
    "rage",
    "upset",
}

SAD_KEYWORDS = {
    "sad",
    "depressed",
    "lonely",
    "hurt",
    "crying",
    "tired",
    "hopeless",
    "down",
    "empty",
    "lost",
}


def detect_emotion(text):
    lowered = text.lower()
    polarity = 0.0

    if TextBlob is not None:
        analysis = TextBlob(text)
        polarity = analysis.sentiment.polarity

    if any(keyword in lowered for keyword in ANGRY_KEYWORDS):
        return "angry"
    if any(keyword in lowered for keyword in SAD_KEYWORDS):
        return "sad"
    if polarity >= 0.25:
        return "happy"
    if polarity <= -0.35:
        return "sad"
    return "neutral"
