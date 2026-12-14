import { useState } from "react";

export default function Flashcard({ front, back, index }) {
  const [flipped, setFlipped] = useState(false);

  return (
    <button
      type="button"
      className={`flashcard ${flipped ? "flipped" : ""}`}
      aria-label={`Flashcard ${index + 1}. Tap to flip.`}
      onClick={() => setFlipped(value => !value)}
    >
      <span className="flashcard-inner">
        <span className="flashcard-face flashcard-front">
          <span className="flashcard-label">Card {index + 1}</span>
          <strong>{front}</strong>
          <span className="flashcard-hint">Tap to flip</span>
        </span>
        <span className="flashcard-face flashcard-back">
          <span className="flashcard-label">Answer</span>
          <span className="flashcard-answer">{back}</span>
          <span className="flashcard-hint">Tap to go back</span>
        </span>
      </span>
    </button>
  );
}
