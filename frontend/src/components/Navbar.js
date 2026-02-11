import React from "react";
import "../css/Navbar.css";

export default function Navbar() {
  return (
    <aside className="sidebar">
      <div className="logo">
        🤖 <span>AI Resume Analyzer</span>
      </div>

      <nav className="menu">
        <a className="active">📊 Dashboard</a>
        <a>📤 Upload Resume</a>
        <a>🧠 Skill Gaps</a>
        <a>💼 Job Matches</a>
        <a>📚 Resources</a>
      </nav>

      <div className="sidebar-bottom">
        <a>⚙️ Settings</a>
        <a>❓ Help</a>
      </div>
    </aside>
  );
}
