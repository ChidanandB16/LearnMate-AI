import { Link } from "react-router-dom";
import { BookOpen, Layers, ListChecks, Sparkles, UploadCloud } from "lucide-react";

const categories = ["Technology", "Programming", "Career", "Business", "Communication"];

const steps = [
  { icon: UploadCloud, title: "Upload your PDF", text: "Notes, a textbook chapter or a research paper. Text-based PDFs work best." },
  { icon: Sparkles, title: "Ask your tutor", text: "Every answer comes back with the page it was taken from." },
  { icon: ListChecks, title: "Practise it", text: "Turn the same material into a quiz or a deck of flashcards." }
];

export default function Home({ document }) {
  return (
    <div className="page">
      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow light">LEARN SOMETHING NEW TODAY</span>
          <h1>Turn curiosity<br />into <em>knowledge.</em></h1>
          <p>Explore lessons, ask questions and make every study session count with your AI learning companion.</p>
          <div className="hero-actions">
            <Link className="button light" to="/dashboard">{document ? "Open my material" : "Upload a PDF"}</Link>
            <Link className="button ghost" to="/tutor">Ask the tutor</Link>
          </div>
        </div>
        <div className="hero-art"><div className="hero-ring ring-one"></div><div className="hero-ring ring-two"></div><div className="hero-book"><BookOpen size={48} /></div><Sparkles className="hero-sparkle" size={25} /></div>
      </section>

      <section className="section">
        <div className="section-heading"><div><span className="eyebrow">EXPLORE YOUR INTERESTS</span><h2>Learn by category</h2></div></div>
        <div className="category-list">
          {categories.map((category, i) => <button key={category} className={`category-chip chip-${i}`}>{category}</button>)}
        </div>
      </section>

      <section className="section">
        <div className="section-heading"><div><span className="eyebrow">HOW IT WORKS</span><h2>One PDF, three ways to study</h2></div></div>
        <div className="step-grid">
          {steps.map(({ icon: Icon, title, text }) => (
            <article className="step-card" key={title}>
              <div className="step-icon"><Icon size={19} /></div>
              <strong>{title}</strong>
              <p>{text}</p>
            </article>
          ))}
        </div>
      </section>

      {document && (
        <section className="section">
          <div className="panel action-panel resume-panel">
            <div><span className="eyebrow">CURRENT MATERIAL</span><h3>{document.filename}</h3><p>{document.pages} pages · {document.chunks_indexed} chunks indexed and ready.</p></div>
            <div className="resume-actions">
              <Link className="button primary" to="/tutor">Ask a question</Link>
              <Link className="button secondary" to="/flashcards">Make flashcards</Link>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
