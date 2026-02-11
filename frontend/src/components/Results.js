import React from "react";
import "../css/Results.css";

export default function Results() {

  return (
    <div className="panel">
      <h3>Resume Insights</h3>

      <ul className="insight-list">
        <li>⚠️ Add measurable achievements to experience</li>
        <li>⚠️ Improve summary with role-specific keywords</li>
        <li>✅ Education section is well structured</li>
        <li>⚠️ Formatting consistency can be improved</li>
      </ul>
    </div>
  );
}

export function SkillAnalysis(){
  return (
    <div className="panel">
      <h3>Skill Analysis</h3>

      <div className="skill">
        <span>React.js</span>
        <div className="bar">
          <div style={{ width: "80%" }} />
        </div>
        <small>Strong</small>
      </div>

      <div className="skill">
        <span>Python</span>
        <div className="bar">
          <div style={{ width: "70%" }} />
        </div>
        <small>Good</small>
      </div>

      <div className="skill">
        <span>SQL</span>
        <div className="bar low">
          <div style={{ width: "40%" }} />
        </div>
        <small>Needs Improvement</small>
      </div>
    </div>
  );
}
