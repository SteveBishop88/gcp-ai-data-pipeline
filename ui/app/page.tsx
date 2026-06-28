'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useChatStore } from './store';
import { Send, Bot, User, Terminal, Sparkles, Trash2, Database } from 'lucide-react';

export default function Home() {
  const [input, setInput] = useState('');
  const { messages, isLoading, addMessage, setIsLoading, clearChat } = useChatStore();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scrolls the chat window down to the latest message as they stream in
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userQuestion = input.trim();
    setInput(''); 

    addMessage({ role: 'user', content: userQuestion });
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: userQuestion }),
      });

      if (!response.ok) {
        throw new Error(`Server returned status: ${response.status}`);
      }

      const data = await response.json();

      addMessage({
        role: 'assistant',
        content: data.answer,
        sources: data.sources,
      });

    } catch (error) {
      console.error('Failed to query backend pipeline:', error);
      addMessage({
        role: 'assistant',
        content: '⚠️ Error: Failed to connect to local intelligence server. Ensure your Uvicorn app is running on port 8000.',
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="flex h-screen bg-slate-50 text-slate-900 antialiased selection:bg-sky-500/20">
      
      {/* Side Brand Panel (Clean Pale Blue Aesthetic with FULL Pipeline Metadata) */}
      <div className="hidden md:flex w-80 flex-col justify-between border-r border-slate-200 bg-slate-100 p-6">
        <div className="space-y-6">
          {/* Header Title */}
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 shadow-md shadow-sky-500/10">
              <Database className="h-5 w-5 text-white" />
            </div>
            <div>
              <h1 className="font-semibold text-sm leading-none tracking-tight text-slate-800">GCP Data Pipeline</h1>
              <span className="text-xs text-slate-500 font-medium">Sponsor Analytics Node</span>
            </div>
          </div>
          
          {/* Target Status Specs */}
          <div className="rounded-xl border border-slate-200 bg-white p-4 space-y-2 shadow-sm">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Sparkles className="h-3 w-3 text-sky-500" /> Warehouse Status
            </p>
            <div className="space-y-1.5 pt-1">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-500">Target Storage:</span>
                <span className="text-emerald-600 font-mono font-semibold">BigQuery Active</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-500">Target Table:</span>
                <span className="text-sky-700 font-mono">clean_sponsor_data</span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-500">LLM Inference:</span>
                <span className="text-purple-600 font-mono">Local Llama3</span>
              </div>
            </div>
          </div>

          {/* Running Terminal Trace Logs */}
          <div className="space-y-2">
            <span className="text-xs font-bold text-slate-400 tracking-wider uppercase block font-mono">Pipeline Logs</span>
            <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 text-[11px] font-mono text-slate-600 space-y-2 leading-relaxed shadow-inner">
              <div className="text-slate-400">[11:03:12] PySpark ETL Complete</div>
              <div className="text-slate-400">[11:03:15] Storage tier mapped to cloud</div>
              <div className="text-emerald-600 font-medium">[API READY] Listening on port 8000</div>
            </div>
          </div>
        </div>
        
        {/* Footer info text */}
        <div className="text-xs text-slate-400 font-medium">
          Plan Sponsor Reporting Node v1.0
        </div>
      </div>

      {/* Main Container Layer */}
      <div className="flex flex-1 flex-col bg-white">
        
        {/* Top Header Bar with Dynamic Clear Utility */}
        <div className="flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 md:px-8 shadow-sm">
          <div className="text-sm font-semibold text-slate-700 md:hidden flex items-center gap-2">
            <Database className="h-4 w-4 text-sky-600" /> Sponsor Intelligence
          </div>
          <div className="hidden md:block text-xs font-medium text-slate-400">
            Pipeline Connection: <span className="text-emerald-600 font-semibold">Live Snapshot Active</span>
          </div>

          {/* Clear Session Trigger Button */}
          {messages.length > 0 && (
            <button
              onClick={clearChat}
              className="flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-rose-600 shadow-sm transition-all hover:bg-rose-50 hover:border-rose-200 active:scale-95 cursor-pointer"
              title="Clear entire session data"
            >
              <Trash2 className="h-3.5 w-3.5" />
              Clear Conversation
            </button>
          )}
        </div>
        
        {/* Messages Scrolling Grid */}
        <div className="flex-1 overflow-y-auto bg-slate-50/50 px-4 py-8 md:px-8">
          <div className="mx-auto max-w-3xl space-y-6">
            
            {messages.length === 0 && (
              <div className="flex flex-col items-center justify-center py-20 text-center space-y-4">
                <div className="h-12 w-12 rounded-2xl bg-white border border-slate-200 flex items-center justify-center text-slate-400 shadow-sm">
                  <Bot className="h-6 w-6 text-sky-600" />
                </div>
                <div className="space-y-1.5">
                  <h2 className="text-base font-semibold tracking-tight text-slate-800">Plan Sponsor Warehouse Agent</h2>
                  <p className="text-sm text-slate-500 max-w-md">
                    Ask analytical questions regarding group counts, metrics, or enrollment data cached from your cloud repository.
                  </p>
                </div>
              </div>
            )}

            {messages.map((msg) => (
              <div key={msg.id} className={`flex gap-4 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                {msg.role === 'assistant' && (
                  <div className="flex h-8 w-8 shrink-0 select-none items-center justify-center rounded-lg border border-slate-200 bg-white text-sky-600 shadow-sm">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                
                <div className={`flex flex-col max-w-[85%] space-y-2 rounded-2xl px-4 py-3 text-sm shadow-sm font-normal leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-sky-600 text-white rounded-br-none'
                    : 'bg-white border border-slate-200 text-slate-800 rounded-bl-none'
                }`}>
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  
                  {/* Sources Display */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-3 pt-2 border-t border-slate-100 text-[11px] text-slate-400">
                      <span className="font-semibold block text-slate-500 uppercase tracking-wider text-[10px] mb-1">Lineage Trace:</span>
                      <ul className="list-disc pl-4 space-y-0.5">
                        {msg.sources.map((src, idx) => (
                          <li key={idx} className="italic text-slate-600">{src}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                {msg.role === 'user' && (
                  <div className="flex h-8 w-8 shrink-0 select-none items-center justify-center rounded-lg border border-sky-200 bg-sky-50 text-sky-700 shadow-sm">
                    <User className="h-4 w-4" />
                  </div>
                )}
              </div>
            ))}

            {/* Light Mode Shimmering Skeleton Loader */}
            {isLoading && (
              <div className="flex gap-4 justify-start">
                <div className="flex h-8 w-8 animate-pulse items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-300">
                  <Bot className="h-4 w-4" />
                </div>
                <div className="flex flex-col space-y-2 rounded-2xl rounded-bl-none border border-slate-200 bg-white px-4 py-3 w-3/4 shadow-sm">
                  <div className="h-3 w-1/3 animate-pulse rounded-md bg-slate-100" />
                  <div className="h-3 w-5/6 animate-pulse rounded-md bg-slate-100" />
                  <div className="h-3 w-2/3 animate-pulse rounded-md bg-slate-100" />
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Bottom Sticky Input Form */}
        <div className="border-t border-slate-200 bg-white px-4 py-4 md:px-8">
          <form onSubmit={handleSubmit} className="mx-auto max-w-3xl flex items-center gap-3 relative">
            <input
              type="text"
              value={input}
              onChange={(e) => e.target.value.length <= 500 && setInput(e.target.value)}
              placeholder="Ask a question about the cached BigQuery warehouse snapshot..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3.5 pr-12 text-sm text-slate-900 placeholder-slate-400 shadow-inner focus:border-sky-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-sky-500/30 transition-all duration-200"
              disabled={isLoading}
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 flex h-9 w-9 items-center justify-center rounded-lg bg-sky-600 text-white shadow-md transition-all duration-200 hover:bg-sky-500 active:scale-95 disabled:pointer-events-none disabled:opacity-40 cursor-pointer"
            >
              <Send className="h-4 w-4" />
            </button>
          </form>
        </div>

      </div>
    </main>
  );
}