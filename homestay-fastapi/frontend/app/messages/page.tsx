"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatTime } from "@/lib/time";
import type { Conversation } from "@/lib/types";

export default function InboxPage() {
  const { user, ready } = useAuth();
  const [conversations, setConversations] = useState<Conversation[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (user) api.inbox().then(setConversations).catch((e: Error) => setError(e.message));
  }, [user]);

  if (ready && !user) return <p className="text-gray-500">Please log in to see your messages.</p>;

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Messages</h1>
      {error && <p className="text-primary">{error}</p>}
      {!error && !conversations && <p className="text-gray-500">Loading...</p>}
      {conversations?.length === 0 && (
        <p className="text-gray-500">No messages yet. Open a listing to message its host.</p>
      )}
      <div className="space-y-3">
        {conversations?.map((c) => (
          <Link key={c.user_id} href={`/messages/${c.user_id}`} className="card block hover:shadow-md transition">
            <div className="flex justify-between gap-4">
              <p className="font-semibold">{c.name}</p>
              <p className="text-xs text-gray-400">{formatTime(c.last_at)}</p>
            </div>
            <p className="text-sm text-gray-500 truncate">{c.last_text}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
