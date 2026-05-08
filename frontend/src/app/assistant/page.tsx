"use client";

import { useState } from "react";
import { askAssistant } from "@/lib/api";
import type { LLMResponse } from "@/lib/types";

export default function AssistantPage() {
  const [prompt, setPrompt] = useState("");
  const [response, setResponse] = useState<LLMResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<{ role: string; content: string }[]>([]);

  const handleAsk = async () => {
    if (!prompt.trim()) return;
    const question = prompt;
    setPrompt("");
    setHistory((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);
    try {
      const res = await askAssistant(question);
      setResponse(res);
      setHistory((prev) => [...prev, { role: "assistant", content: res.content }]);
    } catch {
      setHistory((prev) => [...prev, { role: "assistant", content: "Failed to get response." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-bold">Financial Assistant</h1>
      <p className="text-sm text-gray-500">
        Ask about any stock, metric, or investment decision. I search the web and analyze data.
      </p>

      <div className="space-y-4">
        {history.map((msg, i) => (
          <div key={i} className={`rounded-lg border p-4 ${msg.role === "user" ? "bg-blue-50" : "bg-white"}`}>
            <p className="mb-1 text-xs font-semibold text-gray-400">
              {msg.role === "user" ? "You" : "Assistant"}
            </p>
            <p className="whitespace-pre-wrap text-sm">{msg.content}</p>
          </div>
        ))}

        {loading && (
          <div className="rounded-lg border bg-white p-4">
            <p className="text-sm text-gray-400">Thinking...</p>
          </div>
        )}
      </div>

      <div className="flex gap-3">
        <input
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && (e.preventDefault(), handleAsk())}
          placeholder='e.g. "Why did NVDA drop last week?" or "Compare AMD and NVDA"'
          className="flex-1 rounded border px-3 py-2 text-sm"
        />
        <button
          onClick={handleAsk}
          disabled={loading || !prompt.trim()}
          className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
        >
          Ask
        </button>
      </div>

      <div className="rounded-lg border bg-gray-50 p-4">
        <h3 className="mb-2 text-sm font-semibold">Example questions</h3>
        <div className="space-y-1 text-sm text-gray-600">
          <button onClick={() => setPrompt("Why did NVDA drop this week?")} className="block hover:text-blue-600">"Why did NVDA drop this week?"</button>
          <button onClick={() => setPrompt("Compare AMD and NVDA fundamentals")} className="block hover:text-blue-600">"Compare AMD and NVDA fundamentals"</button>
          <button onClick={() => setPrompt("What does P/E ratio mean for MSFT?")} className="block hover:text-blue-600">"What does P/E ratio mean for MSFT?"</button>
          <button onClick={() => setPrompt("Is XEQT a good long-term hold?")} className="block hover:text-blue-600">"Is XEQT a good long-term hold?"</button>
          <button onClick={() => setPrompt("What is the outlook for the semiconductor sector?")} className="block hover:text-blue-600">"What is the outlook for the semiconductor sector?"</button>
        </div>
      </div>

      {response && response.sources.length > 0 && (
        <div className="rounded-lg border bg-white p-4">
          <h3 className="mb-2 text-sm font-semibold">Sources</h3>
          <div className="space-y-1">
            {response.sources.map((src, i) => (
              <a key={i} href={src.url} target="_blank" rel="noopener noreferrer" className="block text-sm text-blue-600 hover:underline">
                {src.title}
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
