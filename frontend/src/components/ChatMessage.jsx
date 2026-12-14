export default function ChatMessage({ role, content }) {
  return (
    <div className={`message ${role}`}>
      <span className="message-label">{role === "user" ? "You" : "LearnMate AI"}</span>
      <p>{content}</p>
    </div>
  );
}
