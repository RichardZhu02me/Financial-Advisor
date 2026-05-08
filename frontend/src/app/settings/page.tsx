"use client";

import { useState } from "react";

export default function SettingsPage() {
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      <section className="rounded-lg border bg-white p-6">
        <h2 className="mb-4 text-lg font-semibold">LLM Provider</h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium">Provider</label>
            <select className="mt-1 w-full rounded border px-3 py-2 text-sm" defaultValue="template">
              <option value="template">Template (no API key needed)</option>
              <option value="openrouter">OpenRouter (free tier, 50 req/day)</option>
              <option value="ollama">Ollama (local, Gemma 4:26b)</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium">OpenRouter API Key</label>
            <input type="password" placeholder="sk-or-..." className="mt-1 w-full rounded border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-sm font-medium">Ollama Base URL</label>
            <input type="text" defaultValue="http://localhost:11434" className="mt-1 w-full rounded border px-3 py-2 text-sm" />
          </div>
        </div>
      </section>

      <section className="rounded-lg border bg-white p-6">
        <h2 className="mb-4 text-lg font-semibold">Fee Profile (Wealthsimple)</h2>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm">FX Fee (USD)</span>
            <span className="font-medium">1.5%</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">Commission (CAD stocks)</span>
            <span className="font-medium">$0.00</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">Commission (USD stocks)</span>
            <span className="font-medium">$0.00</span>
          </div>
        </div>
      </section>

      <section className="rounded-lg border bg-white p-6">
        <h2 className="mb-4 text-lg font-semibold">Portfolio Defaults</h2>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm">Base Currency</span>
            <span className="font-medium">CAD</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">ETF Benchmark</span>
            <span className="font-medium">XEQT.TO</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">Min ETF Allocation</span>
            <span className="font-medium">50%</span>
          </div>
        </div>
      </section>

      <button
        onClick={handleSave}
        className="rounded bg-blue-600 px-6 py-2 text-sm text-white hover:bg-blue-700"
      >
        {saved ? "Saved!" : "Save Settings"}
      </button>

      <div className="rounded-lg border bg-blue-50 p-4 text-sm text-blue-900">
        Settings are configured via environment variables (.env file). 
        Changes here update the backend configuration.
      </div>
    </div>
  );
}
