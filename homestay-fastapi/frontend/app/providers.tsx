"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { AuthProvider, useAuth } from "@/lib/auth-context";
import { useEffect, useState, type ReactNode } from "react";
import { api, NOTIFICATIONS_READ } from "@/lib/api";

const BADGE_REFRESH_MS = 30000;

function useUnreadCount(): number {
  const { user } = useAuth();
  const pathname = usePathname();
  const [unread, setUnread] = useState(0);

  useEffect(() => {
    if (!user) { setUnread(0); return; }
    // A failed check keeps the last count; the next tick tries again.
    const check = () => api.notifications().then((n) => setUnread(n.unread)).catch(() => {});
    const clear = () => setUnread(0);
    void check();
    const timer = setInterval(check, BADGE_REFRESH_MS);
    window.addEventListener(NOTIFICATIONS_READ, clear);
    return () => {
      clearInterval(timer);
      window.removeEventListener(NOTIFICATIONS_READ, clear);
    };
  }, [user, pathname]);

  return unread;
}

function Nav() {
  const { user, logout } = useAuth();
  const unread = useUnreadCount();
  return (
    <nav className="flex flex-wrap gap-2 items-center justify-between max-w-5xl mx-auto px-6 py-4">
      <Link href="/" className="font-bold text-xl text-primary">HomestayFinder</Link>
      <div className="flex flex-wrap items-center gap-4 text-sm">
        <Link href="/listings">Browse</Link>
        {user && <Link href="/bookings">My trips</Link>}
        {user && <Link href="/messages">Messages</Link>}
        {user && (
          <Link href="/notifications">
            Notifications
            {unread > 0 && (
              <span className="ml-1 text-xs bg-primary text-white rounded-full px-1.5 py-0.5">{unread}</span>
            )}
          </Link>
        )}
        {user?.role === "admin" && <Link href="/analytics">Analytics</Link>}
        {user ? (
          <>
            <span className="text-gray-500">{user.name}</span>
            <button onClick={logout} className="btn-ghost">Logout</button>
          </>
        ) : (
          <>
            <Link href="/login">Login</Link>
            <Link href="/register" className="btn">Sign up</Link>
          </>
        )}
      </div>
    </nav>
  );
}

export function Providers({ children }: { children: ReactNode }) {
  return (
    <AuthProvider>
      <Nav />
      <main className="max-w-5xl mx-auto px-6 py-6">{children}</main>
    </AuthProvider>
  );
}
