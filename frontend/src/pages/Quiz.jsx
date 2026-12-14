import QuizCard from "../components/QuizCard";

export default function Quiz({ document, quiz, busy, notice, round, onGenerate }) {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <span className="eyebrow">PRACTICE MODE</span>
          <h1>Test what you've learned</h1>
          <p>Five questions built from your uploaded PDF.</p>
        </div>
        <button className="button primary" disabled={!document || busy} onClick={onGenerate}>
          {busy ? "Working..." : quiz.length ? "New quiz" : "Generate quiz"}
        </button>
      </div>
      {notice && <div className="notice">{notice}</div>}
      {!document && <div className="empty-state">Upload a PDF in My learning to generate a quiz.</div>}
      {document && quiz.length === 0 && !busy && <div className="empty-state">Your questions will appear here. Press Generate quiz when you're ready.</div>}
      {quiz.length > 0 && <QuizCard key={round} questions={quiz} />}
    </div>
  );
}
