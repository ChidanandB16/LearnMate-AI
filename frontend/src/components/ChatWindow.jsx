import { useState } from "react";
import { Send, Sparkles } from "lucide-react";
import ChatMessage from "./ChatMessage";

export default function ChatWindow({ messages, onSend, disabled }) {
  const [question, setQuestion] = useState("");

  function submit(event) {
    event.preventDefault();
    const value = question.trim();
    if (!value || disabled) return;
    onSend(value);
    setQuestion("");
  }

  return (
    <section className="panel chat-panel">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">YOUR PERSONAL TUTOR</span>
          <h2><Sparkles size={19} /> Ask anything</h2>
        </div>
        <span className="online-dot">AI ready</span>
      </div>
      <div className="messages">
        {messages.length === 0 && (
          <div className="empty-chat">
            <div className="sparkle-orb"><Sparkles size={25} /></div>
            <h3>What would you like to understand?</h3>
            <p>Upload a PDF, then ask questions about its content.</p>
            <div className="suggestions">
              <button onClick={() => setQuestion("Summarize the main concepts.")}>Summarize this document</button>
              <button onClick={() => setQuestion("Explain the most important concept with an example.")}>Explain with an example</button>
            </div>
          </div>
        )}
        {messages.map((message, index) => (
          <ChatMessage key={index} role={message.role} content={message.content} />
        ))}
      </div>
      <form className="chat-input" onSubmit={submit}>
        <input value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask a question about your material..." disabled={disabled} />
        <button className="send-button" aria-label="Send question" disabled={disabled || !question.trim()}><Send size={18} /></button>
      </form>
    </section>
  );
}
