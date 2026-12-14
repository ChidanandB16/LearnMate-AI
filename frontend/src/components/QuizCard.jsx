import { useState } from "react";

export default function QuizCard({ questions }) {
  const [answers, setAnswers] = useState({});
  const [submitted, setSubmitted] = useState(false);

  if (!questions?.length) return null;
  const score = questions.reduce((total, q, i) => total + (answers[i] === q.answer_index ? 1 : 0), 0);

  return (
    <section className="panel quiz-panel">
      <div className="panel-heading">
        <div><span className="eyebrow">CHECK YOUR UNDERSTANDING</span><h2>Practice quiz</h2></div>
        <span className="tag">{questions.length} questions</span>
      </div>
      {questions.map((q, i) => (
        <div className="quiz-question" key={i}>
          <strong>{i + 1}. {q.question}</strong>
          <div className="options">
            {q.options.map((option, j) => (
              <label className={`option ${submitted && j === q.answer_index ? "correct" : ""} ${submitted && answers[i] === j && j !== q.answer_index ? "incorrect" : ""}`} key={j}>
                <input type="radio" name={`q-${i}`} checked={answers[i] === j} disabled={submitted} onChange={() => setAnswers({ ...answers, [i]: j })} />
                {option}
              </label>
            ))}
          </div>
          {submitted && <p className="explanation"> {q.explanation}</p>}
        </div>
      ))}
      {!submitted ? (
        <button className="button primary" onClick={() => setSubmitted(true)} disabled={Object.keys(answers).length !== questions.length}>Check answers</button>
      ) : (
        <div className="score-result">Your score: {score}/{questions.length}</div>
      )}
    </section>
  );
}
