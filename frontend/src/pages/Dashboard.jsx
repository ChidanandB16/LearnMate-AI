import { Link } from "react-router-dom";
import { Brain, Layers, ListChecks, UploadCloud } from "lucide-react";
import FileUpload from "../components/FileUpload";

const quickLinks = [
  { to: "/tutor", icon: Brain, title: "AI tutor", text: "Ask questions and get answers with page references." },
  { to: "/quiz", icon: ListChecks, title: "Practice quiz", text: "Five multiple-choice questions from your PDF." },
  { to: "/flashcards", icon: Layers, title: "Flashcards", text: "Flip through the key terms and definitions." }
];

export default function Dashboard({ document, uploading, notice, onUpload }) {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <span className="eyebrow">YOUR AI STUDY SPACE</span>
          <h1>Learn from your materials</h1>
          <p>Upload a PDF and let LearnMate help you understand it.</p>
        </div>
      </div>

      <div className="workspace-grid">
        <div className="left-column">
          <FileUpload onUpload={onUpload} loading={uploading} />
          {notice && <div className="notice">{notice}</div>}
          {document && (
            <div className="document-card">
              <UploadCloud size={18} />
              <div><strong>{document.filename}</strong><span>{document.pages} pages · {document.chunks_indexed} chunks indexed</span></div>
              <span className="status-pill">Ready</span>
            </div>
          )}
          {!document && <p className="hint-line">Once a PDF is indexed, the tutor, quiz and flashcards all read from it.</p>}
        </div>

        <div className="right-column">
          <div className="quick-grid">
            {quickLinks.map(({ to, icon: Icon, title, text }) => (
              <Link className="quick-card" to={to} key={to}>
                <div className="quick-icon"><Icon size={19} /></div>
                <strong>{title}</strong>
                <p>{text}</p>
                <span className="quick-arrow">Open →</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
