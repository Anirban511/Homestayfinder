"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatTime } from "@/lib/time";
import type { Message } from "@/lib/types";

const REFRESH_MS = 5000;

export default function ThreadPage() {
  const otherId = Number(useParams<{ id: string }>().id);
  const { user, ready } = useAuth();
  const [name, setName] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [text, setText] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(
    () => api.thread(otherId).then(setMessages).catch((e: Error) => setError(e.message)),
    [otherId],
  );

  useEffect(() => {
    if (!user) return;
    api.contact(otherId).then((c) => setName(c.name)).catch((e: Error) => setError(e.message));
    void load();
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, [user, otherId, load]);

  async function send(e: React.FormEvent) {
    e.preventDefault();
    if (!text.trim()) return;
    setSending(true);
    setError("");
    try {
      await api.sendMessage(otherId, text);
      setText("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not send");
    }
    setSending(false);
  }

  if (ready && !user) return <p className="text-gray-500">Please log in to send messages.</p>;

  return (
    <div className="max-w-2xl mx-auto">
      <Link href="/messages" className="text-sm text-gray-500">← All messages</Link>
      <h1 className="text-2xl font-bold my-3">{name || "Conversation"}</h1>
      <div className="space-y-2 mb-4">
        {messages.map((m) => (
          <div key={m.id} className={`flex ${m.sender_id === user?.id ? "justify-end" : "justify-start"}`}>
            <div className={`rounded-2xl px-4 py-2 max-w-[80%] ${m.sender_id === user?.id ? "bg-primary text-white" : "bg-gray-100"}`}>
              <p className="whitespace-pre-wrap break-words">{m.text}</p>
              <p className="text-[10px] opacity-70">{formatTime(m.created_at)}</p>
            </div>
          </div>
        ))}
      </div>
      {error && <p className="text-primary text-sm mb-2">{error}</p>}
      <form onSubmit={send} className="flex gap-2 items-center">
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Write a message..." />
        <button className="btn" disabled={sending || !name}>Send</button>
      </form>
    </div>
  );
}
