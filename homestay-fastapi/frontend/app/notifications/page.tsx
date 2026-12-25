"use client";

import { useEffect, useState } from "react";
import { api, NOTIFICATIONS_READ } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatTime } from "@/lib/time";
import type { Notification } from "@/lib/types";

export default function NotificationsPage() {
  const { user, ready } = useAuth();
  const [items, setItems] = useState<Notification[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return;
    // Show the list with its unread highlights first, then mark it all read.
    api.notifications()
      .then(async (data) => {
        setItems(data.items);
        if (data.unread > 0) {
          await api.readAllNotifications();
          window.dispatchEvent(new Event(NOTIFICATIONS_READ));
        }
      })
      .catch((e: Error) => setError(e.message));
  }, [user]);

  if (ready && !user) return <p className="text-gray-500">Please log in to see your notifications.</p>;

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Notifications</h1>
      {error && <p className="text-primary">{error}</p>}
      {!error && !items && <p className="text-gray-500">Loading...</p>}
      {items?.length === 0 && <p className="text-gray-500">Nothing yet.</p>}
      <div className="space-y-3">
        {items?.map((n) => (
          <div key={n.id} className={`card ${n.read ? "" : "border-primary"}`}>
            <div className="flex justify-between gap-4">
              <p className="font-semibold">{n.title}</p>
              <p className="text-xs text-gray-400">{formatTime(n.created_at)}</p>
            </div>
            <p className="text-sm text-gray-500">{n.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
