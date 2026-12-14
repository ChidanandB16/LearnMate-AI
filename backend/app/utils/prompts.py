"""Prompt templates for the tutor, quiz and flashcard generators.

The grounding rules live in one place so every feature asks the model for the
same thing: answer only from the retrieved context, and say so when the context
is not enough.
"""

TUTOR_INSTRUCTIONS = """You are LearnMate AI, a helpful study tutor.
Answer the student's question using ONLY the supplied context.
If the context does not contain the answer, clearly say that the uploaded material does not provide enough information.
Explain clearly and simply. Do not invent facts. Refer to the source numbers you used, like [Source 1] or [Source 2].
Write plain text only: no markdown symbols such as **, ## or backticks. Use short lines or dashes for lists.
"""


def tutor_prompt(context: str, question: str) -> str:
    return f"""{TUTOR_INSTRUCTIONS}
CONTEXT:
{context}

STUDENT QUESTION:
{question}
"""


def quiz_prompt(context: str, count: int) -> str:
    return f"""Create exactly {count} multiple-choice questions based only on this study material.
Return ONLY valid JSON, no markdown, using this schema:
[
  {{
    "question": "Question text",
    "options": ["A", "B", "C", "D"],
    "answer_index": 0,
    "explanation": "Short explanation"
  }}
]
answer_index must be 0, 1, 2 or 3.

STUDY MATERIAL:
{context}
"""


def flashcard_prompt(context: str, count: int) -> str:
    return f"""Create exactly {count} study flashcards based only on this study material.
Put a short term or question on the front and a clear answer on the back.
Return ONLY valid JSON, no markdown, using this schema:
[
  {{
    "front": "Term or question",
    "back": "Answer or definition in one or two sentences"
  }}
]

STUDY MATERIAL:
{context}
"""
