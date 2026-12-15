# LearnMate AI

An AI-powered learning companion: upload a PDF, ask questions grounded in its content, then turn the same material into a practice quiz or a deck of flashcards.

[Try the live demo](https://learnmate-ai-beta-lake.vercel.app/)

## Screenshots

Five screens from the app I built: home, my learning with a PDF indexed, the AI tutor answering with a page citation, a practice quiz and a flashcard deck. All five are in one PDF.

[Open the screenshots](screenshots/LearnMate-screenshots.pdf)

## Stack
- React + Vite (React Router)
- FastAPI
- Gemini API (`google-genai`)
- pypdf for PDF text
- A cosine-similarity vector store written in plain Python

## Gemini API work

- **Generation model:** `google-genai` calls Gemini using `GEMINI_MODEL`, which defaults to `gemini-3.5-flash-lite`.
- **Embeddings:** PDF text is split into page-aware chunks (1,200 characters with 180-character overlap). `gemini-embedding-001` embeds document chunks in batches of up to 100 with the `RETRIEVAL_DOCUMENT` task type; questions use `RETRIEVAL_QUERY`. Embeddings are requested at 768 dimensions.
- **Retrieval-augmented generation (RAG):** each uploaded document gets one JSON index holding its chunk text, page number and 768-dimension embedding. A question is embedded with `RETRIEVAL_QUERY` and ranked against the chunks by cosine similarity, all in plain Python, so the app needs no vector database. The tutor retrieves up to five relevant chunks for a question; quiz and flashcard generation retrieve up to eight. Tutor context includes source numbers and page labels, which the response uses for citations.
- **Prompt design:** Separate prompt templates tell the tutor to answer only from retrieved context, say when it is insufficient and avoid inventing facts. Quiz and flashcard prompts constrain generated content to the study material and specify the expected fields.
- **Structured JSON output:** Quiz and flashcard calls request `application/json` responses. The backend parses the returned JSON and checks the expected list and item shapes before returning generated content.

## Project structure

```
LearnMate-AI/
├── backend/
│   ├── app/
│   │   ├── core/config.py            settings loaded from .env
│   │   ├── routes/                   upload.py, chat.py, quiz.py, flashcards.py
│   │   ├── services/
│   │   │   ├── pdf_service.py        pypdf text extraction, page by page
│   │   │   ├── chunking.py           page-aware chunking
│   │   │   ├── embedding_service.py  Gemini embeddings
│   │   │   ├── llm_service.py        Gemini client
│   │   │   ├── vector_store.py       cosine-similarity index, one JSON file per document
│   │   │   ├── rag_service.py        indexing, retrieval, tutor answers
│   │   │   └── quiz_service.py       quiz and flashcard generation
│   │   ├── utils/prompts.py          prompt templates
│   │   └── main.py                   FastAPI app and CORS
│   ├── tests/test_smoke.py           keyless smoke test
│   ├── index_store/                  vector indexes, empty until the first upload
│   └── requirements.txt
├── index.py                          Vercel FastAPI entrypoint
├── frontend/
│   ├── src/
│   │   ├── pages/                    Home, Dashboard, Tutor, Quiz, Flashcards
│   │   ├── components/               Navbar, Sidebar, FileUpload, ChatWindow, ChatMessage, QuizCard, Flashcard
│   │   ├── services/api.js           axios calls to the backend
│   │   ├── App.jsx                   routes and shared document state
│   │   └── index.css
│   └── package.json
└── screenshots/
```

## 1. Configure the backend

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

On Windows use `copy .env.example .env`. Add your Gemini API key to `backend/.env`. Never commit this file.

## 2. Run the backend

```bash
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## 3. Run the frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open the URL printed by Vite (usually http://localhost:5173).

## 4. Check the plumbing without an API key

```bash
cd backend
python tests/test_smoke.py
```

This drives the whole flow (upload → retrieve → answer → quiz → flashcards) against a fake Gemini client, so it needs no key and no network.

## Deploy as one service

In production FastAPI serves the React build too, so the whole app runs behind a single URL. Build the frontend into `backend/static` and start the API:

```bash
cd frontend && npm ci && npm run build
rm -rf ../backend/static && cp -r dist ../backend/static
cd ../backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

`app/main.py` mounts `static/` and falls back to `index.html` for client-side routes, so `/tutor`, `/quiz` and `/flashcards` work on a refresh. With no `backend/static` folder the backend behaves exactly as it does in local dev, so the two-terminal workflow above is unchanged.

### Deploy on Vercel

Import the repository using the FastAPI preset, with the repo root as the project root.
`vercel.json` builds Vite and `index.py` exports the FastAPI app. Set `GEMINI_API_KEY`
as a server-side environment variable. Never put the key in a `VITE_` variable.

In the hosted demo, FastAPI returns a signed index to the browser tab rather than
keeping the uploaded PDF or its index on disk. The tab sends the index with tutor,
quiz and flashcard requests, so those requests work across serverless instances.
Only upload material you can share with the Gemini API. The hosted upload limit is
4 MiB and 80 text chunks. Locally, the PDF limit is 15 MiB and indexes are stored on disk.

## MVP workflow
1. Upload a text-based PDF on **My learning**.
2. The backend extracts the text page by page, chunks it, embeds the chunks and writes one cosine-similarity index for the document.
3. On **AI tutor**, ask a question. The app retrieves the closest chunks and sends them to Gemini with instructions to stay grounded in those sources. Every answer lists the page each source came from.
4. On **Practice quiz**, generate five multiple-choice questions, check your answers and see the score.
5. On **Flashcards**, generate a deck of terms and definitions and flip through it.

## API

| Method | Route | Body |
| --- | --- | --- |
| POST | `/api/upload` | multipart `file` (PDF, 4 MiB hosted / 15 MiB local) |
| POST | `/api/chat` | `{ "document_id": "...", "question": "..." }` |
| POST | `/api/quiz` | `{ "document_id": "...", "number_of_questions": 5 }` |
| POST | `/api/flashcards` | `{ "document_id": "...", "number_of_cards": 8 }` |

## Notes
- Scanned/image-only PDFs need OCR; this MVP currently supports PDFs with selectable text.
- Vector indexes are JSON files under `backend/index_store` locally.
- In local mode, uploaded PDFs are stored under `backend/uploads`.
- For production, add authentication, per-user document isolation, file-size limits, rate limiting, background jobs, monitoring and stronger evaluation.
- Do not claim the app prevents all hallucinations. It instructs the model to use retrieved sources and reports when context is insufficient; responses still need testing.
