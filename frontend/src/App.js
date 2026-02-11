// import logo from './logo.svg';
// import './App.css';

// function App() {
//   return (
//     <div className="App">
//       <header className="App-header">
//         <img src={logo} className="App-logo" alt="logo" />
//         <p>
//           Edit <code>src/App.js</code> and save to reload.
//         </p>
//         <a
//           className="App-link"
//           href="https://reactjs.org"
//           target="_blank"
//           rel="noopener noreferrer"
//         >
//           Learn React
//         </a>
//       </header>
//     </div>
//   );
// }

// export default App;



// import './App.css';

// function App() {
//   return (
//     <>
//     <h1>Hello World</h1></>
//   );
// }

// export default App;












// import React from "react";
// import './App.css';


// export default function App() {
//   return (
//     <div className="app">
//       <Sidebar />
//       <main className="content">
//         <Header />
//         <UploadBox />
//         <ScoreCards />
//         <div className="grid">
//           <ResumeInsights />
//           <SkillGaps />
//         </div>
//         <div className="grid">
//           <JobMatches />
//           <Courses />
//         </div>
//       </main>
//     </div>
//   );
// }

// function Sidebar() {
//   return (
//     <aside className="sidebar">
//       <h2>AI Resume Analyzer</h2>
//       <nav>
//         <a className="active">Dashboard</a>
//         <a>Upload Resume</a>
//         <a>Skill Gaps</a>
//         <a>Job Matches</a>
//         <a>Resources</a>
//       </nav>
//     </aside>
//   );
// }

// function Header() {
//   return <h1>Dashboard</h1>;
// }

// function UploadBox() {
//   return (
//     <div className="upload">
//       <p>Drag & Drop or <span>Browse File</span> (PDF / DOCX)</p>
//     </div>
//   );
// }

// function ScoreCards() {
//   const data = [
//     { title: "Skills", value: 78 },
//     { title: "Experience", value: 72 },
//     { title: "Education", value: 85 },
//     { title: "Formatting", value: 65 },
//   ];

//   return (
//     <div className="cards">
//       {data.map(d => (
//         <div key={d.title} className="card">
//           <h4>{d.title}</h4>
//           <strong>{d.value}%</strong>
//         </div>
//       ))}
//     </div>
//   );
// }

// function ResumeInsights() {
//   return (
//     <section className="panel">
//       <h3>Resume Insights</h3>
//       <ul>
//         <li>Add metrics to achievements</li>
//         <li>Use stronger action verbs</li>
//         <li>Improve summary section</li>
//       </ul>
//     </section>
//   );
// }

// function SkillGaps() {
//   return (
//     <section className="panel">
//       <h3>Skill Gaps</h3>
//       <ul>
//         <li>SQL – Intermediate</li>
//         <li>Digital Marketing – Advanced</li>
//         <li>Project Management – Intermediate</li>
//       </ul>
//     </section>
//   );
// }

// function JobMatches() {
//   return (
//     <section className="panel">
//       <h3>Job Matches</h3>
//       <p>Marketing Specialist – 82%</p>
//       <p>Data Analyst – 77%</p>
//       <p>Project Coordinator – 75%</p>
//     </section>
//   );
// }

// function Courses() {
//   return (
//     <section className="panel">
//       <h3>Top Courses</h3>
//       <button>SQL Masterclass</button>
//       <button>Advanced Google Ads</button>
//       <button>Project Management Pro</button>
//     </section>
//   );
// }



import Header from "./components/Header";
import Navbar from "./components/Navbar";
import ScoreCards from "./components/Cards";
import UploadBox from "./components/Upload";
// import Results from "./components/Results";
// import SkillAnalysis from "./components/Results";
import Results, { SkillAnalysis } from "./components/Results";


export default function App() {
  return (
    <div>
      <Header />
      <Navbar />
      <UploadBox />
      <ScoreCards />
      <Results />
      <SkillAnalysis />
    </div>
  );
}