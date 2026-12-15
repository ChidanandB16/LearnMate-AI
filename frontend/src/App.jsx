import { useState } from "react";
import { Route, Routes, useNavigate } from "react-router-dom";
import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import Home from "./pages/Home";
import Dashboard from "./pages/Dashboard";
import Tutor from "./pages/Tutor";
import Quiz from "./pages/Quiz";
import Flashcards from "./pages/Flashcards";
import { askTutor, generateFlashcards, generateQuiz, uploadPdf } from "./services/api";

export default function App() {
  const navigate = useNavigate();
  const [document, setDocument] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [messages, setMessages] = useState([]);
  const [quiz, setQuiz] = useState([]);
  const [flashcards, setFlashcards] = useState([]);
  const [quizRound, setQuizRound] = useState(0);
  const [cardRound, setCardRound] = useState(0);
  const [notice, setNotice] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  async function handleUpload(file) {
    setUploading(true);
    setNotice("");
    setMessages([]);
    setQuiz([]);
    setFlashcards([]);
    try {
      const result = await uploadPdf(file);
      setDocument(result);
      setNotice(`${result.filename} indexed successfully · ${result.chunks_indexed} text chunks`);
      navigate("/dashboard");
    } catch (error) {
      setNotice(error.response?.data?.detail || error.message || "Upload failed.");
    } finally {
      setUploading(false);
    }
  }

  async function handleSend(question) {
    if (!document) return;
    setMessages(current => [...current, { role: "user", content: question }]);
    setBusy(true);
    try {
      const result = await askTutor(document.document_id, question, document.index_token);
      const refs = result.sources
        ?.map(source => `Source ${source.source}: ${source.filename}, page ${source.page ?? "?"}`)
        .join("\n");
      setMessages(current => [...current, {
        role: "assistant",
        content: `${result.answer}\n\n${refs ? "Retrieved references:\n" + refs : ""}`
      }]);
    } catch (error) {
      setMessages(current => [...current, { role: "assistant", content: error.response?.data?.detail || "Sorry, something went wrong." }]);
    } finally {
      setBusy(false);
    }
  }

  async function handleQuiz() {
    if (!document) return;
    setBusy(true);
    setNotice("");
    try {
      setQuiz(await generateQuiz(document.document_id, 5, document.index_token));
      setQuizRound(round => round + 1);
    } catch (error) {
      setNotice(error.response?.data?.detail || "Quiz generation failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleFlashcards() {
    if (!document) return;
    setBusy(true);
    setNotice("");
    try {
      setFlashcards(await generateFlashcards(document.document_id, 8, document.index_token));
      setCardRound(round => round + 1);
    } catch (error) {
      setNotice(error.response?.data?.detail || "Flashcard generation failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app-shell">
      <Sidebar open={menuOpen} onClose={() => setMenuOpen(false)} />
      <main className="main-content">
        <Navbar onMenu={() => setMenuOpen(true)} />
        <Routes>
          <Route path="/" element={<Home document={document} />} />
          <Route
            path="/dashboard"
            element={<Dashboard document={document} uploading={uploading} notice={notice} onUpload={handleUpload} />}
          />
          <Route
            path="/tutor"
            element={<Tutor document={document} messages={messages} busy={busy} onSend={handleSend} />}
          />
          <Route
            path="/quiz"
            element={<Quiz document={document} quiz={quiz} busy={busy} notice={notice} round={quizRound} onGenerate={handleQuiz} />}
          />
          <Route
            path="/flashcards"
            element={<Flashcards document={document} cards={flashcards} busy={busy} notice={notice} round={cardRound} onGenerate={handleFlashcards} />}
          />
        </Routes>
        <footer>LearnMate AI <span>·</span> Learn at your own pace, with a little help from AI.</footer>
      </main>
    </div>
  );
}
