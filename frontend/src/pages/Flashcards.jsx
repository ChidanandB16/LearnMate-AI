import Flashcard from "../components/Flashcard";

export default function Flashcards({ document, cards, busy, notice, round, onGenerate }) {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <span className="eyebrow">REVISION MODE</span>
          <h1>Flashcards</h1>
          <p>{cards.length ? `${cards.length} cards from your PDF. Tap a card to flip it.` : "Key terms and definitions from your uploaded PDF."}</p>
        </div>
        <button className="button primary" disabled={!document || busy} onClick={onGenerate}>
          {busy ? "Working..." : cards.length ? "New deck" : "Generate flashcards"}
        </button>
      </div>
      {notice && <div className="notice">{notice}</div>}
      {!document && <div className="empty-state">Upload a PDF in My learning to build a deck.</div>}
      {document && cards.length === 0 && !busy && <div className="empty-state">Your deck will appear here. Press Generate flashcards when you're ready.</div>}
      {cards.length > 0 && (
        <div className="flashcard-grid" key={round}>
          {cards.map((card, index) => <Flashcard key={index} index={index} front={card.front} back={card.back} />)}
        </div>
      )}
    </div>
  );
}
