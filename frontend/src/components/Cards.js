import React from "react";
import "../css/Cards.css";

export default function ScoreCards() {
  const cards = [
    { title: "Skills Match", value: 78, color: "#22c55e" },
    { title: "Experience", value: 72, color: "#facc15" },
    { title: "Education", value: 85, color: "#22c55e" },
    { title: "Formatting", value: 65, color: "#fb923c" },
  ];

  return (
    <div className="score-cards">
      {cards.map((card) => (
        <div className="score-card" key={card.title}>
          <div>
            <p>{card.title}</p>
            <h3>{card.value}%</h3>
          </div>

          <div
            className="circle"
            style={{
              background: `conic-gradient(${card.color} ${
                card.value * 3.6
              }deg, #e5e7eb 0deg)`,
            }}
          >
            <span>{card.value}%</span>
          </div>
        </div>
      ))}
    </div>
  );
}
