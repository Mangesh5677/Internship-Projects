
import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [customerId, setCustomerId] = useState("1");
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const API = "http://localhost:8080/api/chat";

  const loadHistory = async () => {
    try {
      const response = await axios.get(
        `${API}/history/${customerId}`
      );
      setMessages(response.data);
    } catch (error) {
      alert("Could not load chat history. Check customer ID.");
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const sendMessage = async (e) => {
    e.preventDefault();

    if (!message.trim()) return;

    const userMessage = message;
    setMessage("");
    setLoading(true);

    setMessages((prev) => [
      ...prev,
      { sender: "USER", message: userMessage }
    ]);

    try {
      const response = await axios.post(`${API}/send`, {
        customerId: Number(customerId),
        message: userMessage
      });

      setMessages((prev) => [...prev, response.data]);
    } catch (error) {
      alert("Failed to send message. Check backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <div className="chat-container">
        <header>
          <h2>AI Customer Support</h2>
          <p>Your personal AI assistant</p>
        </header>

        <div className="customer">
          <label>Customer ID: </label>
          <input
            type="number"
            value={customerId}
            onChange={(e) => setCustomerId(e.target.value)}
          />
          <button onClick={loadHistory}>Load Chat</button>
        </div>

        <div className="chat-box">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={
                msg.sender === "USER" ? "user-message" : "bot-message"
              }
            >
              <strong>
                {msg.sender === "USER" ? "You" : "AI Assistant"}
              </strong>
              <p>{msg.message}</p>
            </div>
          ))}

          {loading && <p className="typing">AI is thinking...</p>}
        </div>

        <form onSubmit={sendMessage} className="input-area">
          <input
            type="text"
            placeholder="Type your message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <button type="submit" disabled={loading}>
            Send
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
