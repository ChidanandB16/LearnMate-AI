import axios from "axios";

// In production the React build and the API share one origin, so the default is
// a relative /api. `npm run dev` keeps talking to the local backend.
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

export async function askTutor(documentId, question, indexToken) {
  const { data } = await api.post("/chat", { document_id: documentId, index_token: indexToken, question });
  return data;
}

export async function generateQuiz(documentId, numberOfQuestions = 5, indexToken) {
  const { data } = await api.post("/quiz", {
    document_id: documentId,
    index_token: indexToken,
    number_of_questions: numberOfQuestions
  });
  return data.questions;
}

export async function generateFlashcards(documentId, numberOfCards = 8, indexToken) {
  const { data } = await api.post("/flashcards", {
    document_id: documentId,
    index_token: indexToken,
    number_of_cards: numberOfCards
  });
  return data.flashcards;
}
