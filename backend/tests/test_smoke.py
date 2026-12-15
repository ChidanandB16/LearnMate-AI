"""Keyless smoke test for the LearnMate AI backend.

Gemini is replaced with a deterministic fake, so this proves the
upload -> retrieval -> answer -> quiz -> flashcards plumbing without an API key
and without any network call. Run it from the backend/ directory:

    python tests/test_smoke.py
"""
import hashlib
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("INDEX_PATH", tempfile.mkdtemp(prefix="learnmate-index-"))
os.environ.setdefault("UPLOAD_DIR", tempfile.mkdtemp(prefix="learnmate-uploads-"))
os.environ.setdefault("GEMINI_API_KEY", "stub-key-not-used")

PAGE_ONE = (
    "Photosynthesis is the process plants use to turn light energy into chemical energy. "
    "Chlorophyll, the green pigment inside chloroplasts, absorbs light most strongly in the blue "
    "and red parts of the visible spectrum. The light reactions take place in the thylakoid "
    "membranes and release oxygen as a by-product. The Calvin cycle then fixes carbon dioxide "
    "into glucose using the ATP and NADPH made by the light reactions."
)
PAGE_TWO = (
    "Mitochondria are the organelles that produce ATP through cellular respiration. The Krebs "
    "cycle runs in the mitochondrial matrix, while the electron transport chain sits in the inner "
    "membrane. Mitochondria carry their own circular DNA, which is inherited from the mother, and "
    "they divide independently of the rest of the cell."
)


class FakeGemini:
    """Deterministic stand-in for Gemini: hashed bag-of-words embeddings and canned answers."""

    def __init__(self, dimension=768):
        self.dimension = dimension
        self.calls = []

    def embed(self, text, task_type):
        vector = [0.0] * self.dimension
        for raw in text.lower().split():
            token = "".join(c for c in raw if c.isalnum())
            if not token:
                continue
            bucket = int(hashlib.sha256(token.encode()).hexdigest()[:8], 16) % self.dimension
            vector[bucket] += 1.0
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / norm for value in vector]

    def generate(self, prompt, json_output=False):
        self.calls.append(prompt)
        if '"answer_index"' in prompt:
            body = json.dumps(self._quiz())
            # Bare JSON when the service asked for JSON mode; fenced when it did not.
            return body if json_output else "```json\n" + body + "\n```"
        if '"front"' in prompt:
            return json.dumps(self._cards())
        return self._answer(prompt)

    def _answer(self, prompt):
        context = prompt.split("CONTEXT:", 1)[1].split("STUDENT QUESTION:", 1)[0]
        question = prompt.split("STUDENT QUESTION:", 1)[1]
        words = [w.strip("?.,!").lower() for w in question.split() if len(w.strip("?.,!")) > 3]
        if not any(word in context.lower() for word in words):
            return "The uploaded material does not provide enough information to answer that question."
        page = re.search(r"\[Source 1 - page (\d+)\]", context)
        page_number = page.group(1) if page else "1"
        return f"The material explains this on page {page_number}, quoted in [Source 1]."

    def _quiz(self):
        return [
            {
                "question": f"Sample question {i + 1}?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer_index": i % 4,
                "explanation": "Because the source says so.",
            }
            for i in range(6)
        ]

    def _cards(self):
        return [
            {"front": f"Term {i + 1}", "back": f"Definition {i + 1}."}
            for i in range(10)
        ]


def install_stub(stub=None):
    """Point the services at the fake instead of the real Gemini client."""
    import app.services.embedding_service as embedding_service
    import app.services.quiz_service as quiz_service
    import app.services.rag_service as rag_service

    stub = stub or FakeGemini()
    embedding_service.embed_texts = lambda texts, task_type: [stub.embed(text, task_type) for text in texts]
    rag_service.generate_text = stub.generate
    quiz_service.generate_text = stub.generate
    return stub


def _escape(text):
    return text.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def _wrap(text, width=90):
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return lines


def build_pdf(blank=False):
    """Write a small valid PDF in plain Python, so the test needs no PDF library.

    One Helvetica text block per page; `blank=True` gives a single page with no
    text, which is how a scanned PDF looks to the extractor.
    """
    page_texts = [""] if blank else [PAGE_ONE, PAGE_TWO]
    objects = []
    page_numbers = []
    next_number = 3  # 1 = catalog, 2 = page tree
    for text in page_texts:
        page_number, content_number = next_number, next_number + 1
        next_number += 2
        page_numbers.append(page_number)
        if text:
            body = "".join(f"({_escape(line)}) Tj T*\n" for line in _wrap(text))
            stream = f"BT /F1 11 Tf 56 742 Td 14 TL\n{body}ET".encode("latin-1")
        else:
            stream = b""
        objects.append((page_number,
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {next_number} 0 R >> >> "
            f"/Contents {content_number} 0 R >>".encode()))
        objects.append((content_number,
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"))

    font_number = next_number
    kids = " ".join(f"{number} 0 R" for number in page_numbers)
    objects = [(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
               (2, f"<< /Type /Pages /Kids [{kids}] /Count {len(page_numbers)} >>".encode())] + objects
    objects.append((font_number, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"))

    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for number, body in sorted(objects):
        offsets[number] = len(out)
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref_start = len(out)
    total = font_number + 1
    out += f"xref\n0 {total}\n".encode()
    out += b"0000000000 65535 f \n"
    for number in range(1, total):
        out += f"{offsets[number]:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {total} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF\n".encode()
    return bytes(out)


def main():
    stub = install_stub()
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    failures = []

    def check(name, condition, detail=""):
        print(("PASS  " if condition else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
        if not condition:
            failures.append(name)

    check("GET /health", client.get("/health").json() == {"status": "ok"})

    rejected = client.post("/api/upload", files={"file": ("notes.txt", b"not a pdf", "text/plain")})
    check("non-PDF upload rejected with 400", rejected.status_code == 400, str(rejected.status_code))

    upload = client.post("/api/upload", files={"file": ("biology.pdf", build_pdf(), "application/pdf")})
    check("PDF upload returns 200", upload.status_code == 200, upload.text[:160])
    body = upload.json()
    document_id = body.get("document_id", "")
    check("upload reports 2 pages", body.get("pages") == 2, str(body.get("pages")))
    check("upload indexed 2 chunks (one per page)", body.get("chunks_indexed") == 2, str(body.get("chunks_indexed")))

    stored = os.listdir(os.environ["UPLOAD_DIR"])
    check("uploaded PDF is kept in the uploads folder", len(stored) == 1 and stored[0].endswith(".pdf"), str(stored))

    blank = client.post("/api/upload", files={"file": ("scan.pdf", build_pdf(blank=True), "application/pdf")})
    check("PDF with no selectable text returns 422", blank.status_code == 422, str(blank.status_code))

    again = client.post("/api/upload", files={"file": ("biology.pdf", build_pdf(), "application/pdf")})
    check("re-uploading the same PDF replaces its index", again.status_code == 200 and again.json().get("chunks_indexed") == 2, again.text[:120])

    answer = client.post("/api/chat", json={"document_id": document_id, "question": "What does chlorophyll absorb?"})
    payload = answer.json()
    check("chat returns 200", answer.status_code == 200, answer.text[:160])
    check("answer cites a source", "[Source" in payload.get("answer", ""), payload.get("answer", "")[:120])
    check("sources carry page numbers", payload.get("sources", [{}])[0].get("page") == 1, str(payload.get("sources", [])[:1]))

    mito = client.post("/api/chat", json={"document_id": document_id, "question": "Where does the Krebs cycle run?"}).json()
    check("retrieval picks page 2 for a page-2 question", mito["sources"][0]["page"] == 2, str(mito["sources"][:1]))

    outside = client.post("/api/chat", json={"document_id": document_id, "question": "Who won the 1994 football world cup?"}).json()
    check("not-in-document question is refused", "does not provide enough information" in outside["answer"], outside["answer"][:120])

    quiz = client.post("/api/quiz", json={"document_id": document_id, "number_of_questions": 5})
    questions = quiz.json().get("questions", [])
    check("quiz returns 5 questions", quiz.status_code == 200 and len(questions) == 5, str(len(questions)))
    check("quiz items are well formed", all(len(q["options"]) == 4 and q["answer_index"] in (0, 1, 2, 3) for q in questions))

    cards = client.post("/api/flashcards", json={"document_id": document_id, "number_of_cards": 6})
    flashcards = cards.json().get("flashcards", [])
    check("flashcards return 6 cards", cards.status_code == 200 and len(flashcards) == 6, str(len(flashcards)))
    check("flashcards have front and back", all(c.get("front") and c.get("back") for c in flashcards))

    missing = client.post("/api/chat", json={"document_id": "does-not-exist", "question": "Anything here?"})
    check("unknown document returns 404", missing.status_code == 404, str(missing.status_code))

    check("tutor prompt carried the grounding rule", any("using ONLY the supplied context" in call for call in stub.calls))

    print()
    if failures:
        print(f"{len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print(f"All checks passed. Gemini calls made: {len(stub.calls)} (all served by the stub, no network).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
