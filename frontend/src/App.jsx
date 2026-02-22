import { useState, useRef, useEffect } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  
  // Ref for auto-scrolling to the bottom of the chat
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setUploadStatus("Uploading & processing...");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setUploadStatus(data.message || "Upload complete!");
    } catch (err) {
      setUploadStatus("Upload failed. Is the backend running?");
    } finally {
      setIsUploading(false);
    }
  };

  const handleAsk = async () => {
    if (!question.trim()) return
    const userMessage = { role: "user", content: question }
    setMessages((prev) => [...prev, userMessage])
    setQuestion("")
    setLoading(true)

    // Add an empty bot message that we'll fill in as chunks arrive
    setMessages((prev) => [...prev, { role: "bot", content: "" }])

    try {
      const res = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      })

      const reader = res.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)

        // Update the last message (the bot's) by appending each chunk
        setMessages((prev) => {
          const updated = [...prev]
          updated[updated.length - 1] = {
            role: "bot",
            content: updated[updated.length - 1].content + chunk,
          }
          return updated
        })
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "bot", content: "Something went wrong. Please try again." },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleAsk();
  };

  return (
    <div className="clr-container">
      <h1 className="clr-title">chatpdf</h1>

      {/* Upload Section */}
      <div className="clr-card">
        <h3 style={{ margin: "0 0 8px 0", fontSize: "18px" }}>1. Select Document</h3>
        <p style={{ margin: 0, color: "var(--clr-text-secondary)", fontSize: "14px" }}>
          Upload a PDF to start analyzing it.
        </p>
        
        <div className="file-input-wrapper">
          <label className="custom-file-upload">
            <input 
              type="file" 
              accept=".pdf" 
              onChange={(e) => {
                setFile(e.target.files[0]);
                setUploadStatus(""); // Clear previous status
              }} 
            />
            {file ? file.name : "Choose PDF..."}
          </label>
          
          <button 
            className="clr-btn" 
            onClick={handleUpload}
            disabled={!file || isUploading}
          >
            {isUploading ? "Uploading..." : "Upload"}
          </button>
        </div>
        {uploadStatus && (
          <p style={{ color: "var(--clr-text-secondary)", fontSize: "13px", marginTop: "12px", marginBottom: 0 }}>
            {uploadStatus}
          </p>
        )}
      </div>

      {/* Chat Section */}
      <div className="chat-container">
        <div className="chat-messages">
          {messages.length === 0 && (
            <div className="empty-state">
              Upload a PDF above, then ask a question to get started.
            </div>
          )}
          
          {messages.map((msg, i) => (
            <div key={i} className={`message-wrapper ${msg.role}`}>
              <div className="message-bubble">
                {msg.content}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="message-wrapper bot">
              <span className="typing-indicator">Analyzing document...</span>
            </div>
          )}
          {/* Invisible div to scroll to */}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="chat-input-area flex items-center">
          <input
            type="text"
            className="chat-input"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Message..."
          />
          <button className="send-btn" onClick={handleAsk}>
            <i class="bi bi-send"></i>
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;