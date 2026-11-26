"use client";

export const instant = false;

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/auth-store";
import { useRequireAuth } from "@/hooks/useRequireAuth";

const links = [
  { href: "/student/dashboard", label: "Home", icon: "🏠" },
  { href: "/student/topics", label: "Topics", icon: "📚" },
  { href: "/student/learn", label: "Learn", icon: "🧠" },
  { href: "/student/daily-quiz", label: "Quiz", icon: "✅" },
];

export default function StudentShell({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const { ready } = useRequireAuth(["student"]);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    setMenuOpen(false);
  }, [pathname]);

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  if (!ready) {
    return (
      <div className="min-h-screen bg-slate-950 text-white">
        <div className="flex min-h-screen items-center justify-center">
          <p className="text-slate-400">Loading...</p>
        </div>
        <div className="hidden">{children}</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white flex flex-col">
      <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/95 backdrop-blur">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <Link
            href="/student/dashboard"
            className="font-bold text-emerald-400 text-lg"
          >
            LearnRight
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={
                  pathname === link.href
                    ? "text-emerald-400 font-medium"
                    : "text-slate-400 hover:text-white"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>

          <div className="flex items-center gap-2">
            <span className="text-slate-400 text-sm hidden sm:inline max-w-[120px] truncate">
              {user?.full_name || "Student"}
            </span>

            <button
              onClick={handleLogout}
              className="hidden md:inline-flex min-h-11 items-center rounded-xl border border-slate-700 px-4 py-2 text-sm hover:border-slate-500"
            >
              Log out
            </button>

            <button
              type="button"
              aria-label="Open menu"
              onClick={() => setMenuOpen((v) => !v)}
              className="md:hidden inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl border border-slate-700 hover:border-slate-500"
            >
              {menuOpen ? (
                <span className="text-xl leading-none">✕</span>
              ) : (
                <span className="text-xl leading-none">☰</span>
              )}
            </button>
          </div>
        </div>

        {menuOpen && (
          <div className="md:hidden border-t border-slate-800 bg-slate-900 px-4 py-3 space-y-1">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`block min-h-12 rounded-xl px-4 py-3 text-base ${
                  pathname === link.href
                    ? "bg-emerald-500/15 text-emerald-400"
                    : "text-slate-200 hover:bg-slate-800"
                }`}
              >
                <span className="mr-2">{link.icon}</span>
                {link.label}
              </Link>
            ))}
            <button
              onClick={handleLogout}
              className="w-full text-left min-h-12 rounded-xl px-4 py-3 text-base text-red-300 hover:bg-slate-800"
            >
              Log out
            </button>
          </div>
        )}
      </header>

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 py-6 pb-28 md:pb-8">
        {children}
      </main>

      <nav
        className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t border-slate-800 bg-slate-950/95 backdrop-blur safe-bottom"
        style={{ paddingBottom: "env(safe-area-inset-bottom, 0px)" }}
      >
        <div className="grid grid-cols-4 max-w-5xl mx-auto">
          {links.map((link) => {
            const active = pathname === link.href;
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`flex flex-col items-center justify-center min-h-14 gap-0.5 text-xs font-medium ${
                  active ? "text-emerald-400" : "text-slate-400"
                }`}
              >
                <span className="text-lg leading-none">{link.icon}</span>
                <span>{link.label}</span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}