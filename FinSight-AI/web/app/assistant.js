"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";

export default function Assistant({ profile, disabled }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function ask(event) {
    event.preventDefault();
    setError("");
    setAnswer("");
    setLoading(true);
    try {
      const response = await fetch("/api/agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, profile_type: profile }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to complete the request.");
      setAnswer(data.response);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card assistant-card" id="assistant">
      <div className="section-head">
        <div><div className="eyebrow">YOUR FINANCIAL COPILOT</div><h2>Ask FinSight <span className="sparkle">✳</span></h2></div>
        <span className="pill">DETERMINISTIC ANALYSIS</span>
      </div>
      <p className="muted">Ask about your transactions, spending, cash flow, or forecasts.</p>
      <div className="prompts">
        {["Summarize my finances", "Show my top expenses", "Show monthly cash flow"].map((prompt) =>
          <button type="button" className="prompt" key={prompt} onClick={() => setQuestion(prompt)}>{prompt} ↗</button>
        )}
      </div>
      <form className="ask-form" onSubmit={ask}>
        <label className="sr-only" htmlFor="question">Ask a financial question</label>
        <input id="question" value={question} onChange={(event) => setQuestion(event.target.value)} minLength={3} maxLength={1000} placeholder="What would you like to understand?" required />
        <button className="primary" type="submit" disabled={loading || disabled}>{loading ? "Analyzing…" : "Ask FinSight ↗"}</button>
      </form>
      {disabled && <p className="subtle">Add a transaction to start an analysis.</p>}
      {error && <div className="alert" role="alert">{error}</div>}
      {answer && <div className="agent-answer"><ReactMarkdown>{answer}</ReactMarkdown></div>}
    </section>
  );
}
