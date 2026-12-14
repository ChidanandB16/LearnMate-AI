import { Menu } from "lucide-react";
import { useLocation } from "react-router-dom";

const pageNames = {
  "/": "Discover",
  "/dashboard": "My learning",
  "/tutor": "AI tutor",
  "/quiz": "Practice quiz",
  "/flashcards": "Flashcards"
};

export default function Navbar({ onMenu }) {
  const { pathname } = useLocation();
  const current = pageNames[pathname] || "Discover";

  return (
    <header className="topbar">
      <button className="mobile-menu" aria-label="Open menu" onClick={onMenu}><Menu /></button>
      <div className="breadcrumb">Learning space <span>/</span> {current}</div>
      <div className="profile"><span className="avatar">S</span><span>Student</span></div>
    </header>
  );
}
