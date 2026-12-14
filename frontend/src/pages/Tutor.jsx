import ChatWindow from "../components/ChatWindow";

export default function Tutor({ document, messages, busy, onSend }) {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <span className="eyebrow">ASK YOUR MATERIAL</span>
          <h1>AI tutor</h1>
          <p>{document ? `Answers are grounded in ${document.filename}.` : "Upload a PDF in My learning, then ask questions about it."}</p>
        </div>
      </div>
      {!document && <div className="notice">No PDF indexed yet. Go to My learning to upload one.</div>}
      <ChatWindow messages={messages} onSend={onSend} disabled={!document || busy} />
      {busy && <div className="loading-note">LearnMate is thinking...</div>}
    </div>
  );
}
