import { NavLink } from "react-router-dom";
import { BookOpen, Brain, Compass, GraduationCap, Layers, ListChecks, Sparkles, X } from "lucide-react";

const navItems = [
  { to: "/", label: "Discover", icon: Compass, end: true },
  { to: "/dashboard", label: "My learning", icon: BookOpen },
  { to: "/tutor", label: "AI tutor", icon: Brain },
  { to: "/quiz", label: "Practice quiz", icon: ListChecks },
  { to: "/flashcards", label: "Flashcards", icon: Layers }
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <button className="sidebar-close" aria-label="Close menu" onClick={onClose}><X size={18} /></button>
        <div className="brand"><div className="brand-icon"><GraduationCap size={22} /></div><span>learnmate<span className="brand-ai">.ai</span></span></div>
        <div className="side-label">LEARNING SPACE</div>
        {navItems.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
            onClick={onClose}
          >
            <Icon size={18} /> {label}
          </NavLink>
        ))}
        <div className="sidebar-bottom"><div className="mini-orb"><Sparkles size={16} /></div><strong>Learn smarter</strong><p>Your personal AI study companion.</p></div>
      </aside>
      {open && <div className="drawer-overlay" onClick={onClose} />}
    </>
  );
}
