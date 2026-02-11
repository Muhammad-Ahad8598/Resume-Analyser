
import React from "react";
import "../css/Header.css";

export default function Header() {
  return (
    <div className="header">
      <h1>AI Resume Analyzer</h1>

      <div className="header-right">
        <button className="workspace">
          Bemie ⌄
        </button>
        <img
          className="avatar"
          src="https://i.pravatar.cc/40"
          alt="user"
        />
      </div>
    </div>
  );
}
