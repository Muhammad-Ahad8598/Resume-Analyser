import React from "react";
import "../css/Upload.css";
import { useRef, useState } from "react";

export default function UploadBox() {
  const fileRef = useRef();
  const [file, setFile] = useState(null);

  const handleFile = (f) => {
    if (!f) return;
    setFile(f);
  };

  return (
    <div
      className="upload-box"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        handleFile(e.dataTransfer.files[0]);
      }}
      onClick={() => fileRef.current.click()}
    >
      <input
        type="file"
        ref={fileRef}
        hidden
        accept=".pdf,.doc,.docx"
        onChange={(e) => handleFile(e.target.files[0])}
      />

      {!file ? (
        <>
          <h4>Drag & Drop your resume here</h4>
          <p>
            or <span>Browse file</span> (PDF / DOCX)
          </p>
        </>
      ) : (
        <div className="file-preview">
          <strong>{file.name}</strong>
          <p>Ready for analysis</p>
        </div>
      )}
    </div>
  );
}
