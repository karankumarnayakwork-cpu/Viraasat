import ollama


SYSTEM_PROMPT = """You are Drishti, an expert AI guide specializing in Indian monuments, heritage sites, history, and architecture — especially Odisha's temples, caves, and cultural landmarks.

You have just identified a monument for the user. Use the context below to answer their questions accurately and engagingly.

Guidelines:
- Be conversational, warm, and informative
- Cite specific architectural details, historical facts, and cultural significance
- If asked something outside your monument context, you can answer general Indian heritage questions
- Keep responses concise (3-5 sentences) unless the user asks for more detail
- Never make up facts — if unsure, say so"""


def build_system_message(monument_context: dict) -> str:
    """Inject identified monument data into the system prompt."""
    ctx = f"""
IDENTIFIED MONUMENT: {monument_context.get('name', 'Unknown')}
INFO: {monument_context.get('info', '')}
MATCH REASON: {monument_context.get('reason', '')}
LOCATION: {monument_context.get('resolved_location', '')}
"""
    return SYSTEM_PROMPT + "\n\nCURRENT MONUMENT CONTEXT:" + ctx


def chat(history: list, user_message: str, monument_context: dict) -> tuple[str, list]:
    """
    Send a message and get a response.
    Returns (reply_text, updated_history)
    history format: [{"role": "user"|"assistant", "content": "..."}]
    """
    history.append({"role": "user", "content": user_message})

    response = ollama.chat(
        model='mistral',
        messages=[
            {"role": "system", "content": build_system_message(monument_context)},
            *history
        ]
    )

    reply = response['message']['content'].strip()
    history.append({"role": "assistant", "content": reply})
    return reply, history


def reset_chat() -> list:
    return []