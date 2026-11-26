"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/auth-store";
import { useRequireAuth } from "@/hooks/useRequireAuth";

const links = [
  { href: "/admin/dashboard", label: "Dashboard" },
  { href: "/admin/reviews", label: "AI Reviews" },
  { href: "/admin/students", label: "Students" },
];

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, hydrate, logout } = useAuthStore();
  const [menuOpen, setMenuOpen] = useState(false);
  const { ready } = useRequireAuth(["admin"]);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    setMenuOpen(false);
  }, [pathname]);

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  // Public signup — no shell
if (pathname === "/admin/signup") {
  return <>{children}</>;
}

// Still checking auth — show loading BUT keep children mounted
if (!ready) {
  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-slate-400">Loading...</p>
      </div>
      {/* Required so Next.js can validate the page segment */}
      <div className="hidden">{children}</div>
    </div>
  );
}

  return (
    <div className="min-h-screen bg-slate-950 text-white flex flex-col">
      <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/95 backdrop-blur">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <Link href="/admin/dashboard" className="font-bold text-sky-400 text-lg">
            LearnRight Admin
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={
                  pathname === link.href
                    ? "text-sky-400 font-medium"
                    : "text-slate-400 hover:text-white"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>

          <div className="flex items-center gap-2">
            <span className="text-slate-400 text-sm hidden sm:inline">
              {user?.full_name || "Admin"}
            </span>
            <button
              onClick={handleLogout}
              className="hidden md:inline-flex min-h-11 items-center rounded-xl border border-slate-700 px-4 py-2 text-sm"
            >
              Log out
            </button>
            <button
              type="button"
              aria-label="Menu"
              onClick={() => setMenuOpen((v) => !v)}
              className="md:hidden min-h-11 min-w-11 rounded-xl border border-slate-700"
            >
              {menuOpen ? "✕" : "☰"}
            </button>
          </div>
        </div>

        {menuOpen && (
          <div className="md:hidden border-t border-slate-800 bg-slate-900 px-4 py-3 space-y-1">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`block min-h-12 rounded-xl px-4 py-3 ${
                  pathname === link.href
                    ? "bg-sky-500/15 text-sky-400"
                    : "text-slate-200"
                }`}
              >
                {link.label}
              </Link>
            ))}
            <button
              onClick={handleLogout}
              className="w-full text-left min-h-12 rounded-xl px-4 py-3 text-red-300"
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
        className="md:hidden fixed bottom-0 inset-x-0 z-40 border-t border-slate-800 bg-slate-950/95 backdrop-blur"
        style={{ paddingBottom: "env(safe-area-inset-bottom, 0px)" }}
      >
        <div className="grid grid-cols-3">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`flex flex-col items-center justify-center min-h-14 text-xs ${
                pathname === link.href ? "text-sky-400" : "text-slate-400"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      </nav>
    </div>
  );
}