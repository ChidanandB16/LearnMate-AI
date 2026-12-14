import axios from "axios";

// In production the React build is served by FastAPI on the same origin, so the
// default is a relative /api. `npm run dev` keeps talking to the local backend.
const baseURL =
  import.meta.env.VITE_API_URL ||
  (import.meta.env.PROD ? "/api" : "http://localhost:8000/api");

const api = axios.create({
  baseURL,
  timeout: 120000
});

export async function uploadPdf(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/upload", form);
  return data;
}

export async function askTutor(documentId, question) {
  const { data } = await api.post("/chat", { document_id: documentId, question });
  return data;
}

export async function generateQuiz(documentId, numberOfQuestions = 5) {
  const { data } = await api.post("/quiz", {
    document_id: documentId,
    number_of_questions: numberOfQuestions
  });
  return data.questions;
}

export async function generateFlashcards(documentId, numberOfCards = 8) {
  const { data } = await api.post("/flashcards", {
    document_id: documentId,
    number_of_cards: numberOfCards
  });
  return data.flashcards;
}
