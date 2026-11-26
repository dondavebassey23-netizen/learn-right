import Link from "next/link";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-slate-950 text-white flex flex-col items-center justify-center px-4">
      <div className="max-w-xl text-center space-y-6">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tight">
          LearnRight
        </h1>
        <p className="text-slate-300 text-lg">
          Personalized Mathematics learning for students across Nigeria and Africa —
          via web and WhatsApp.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
          <Link
            href="/signup"
            className="rounded-xl bg-emerald-500 hover:bg-emerald-600 px-6 py-3 font-semibold text-slate-950"
          >
            Get started
          </Link>
          <Link
            href="/login"
            className="rounded-xl border border-slate-600 hover:border-slate-400 px-6 py-3 font-semibold"
          >
            Log in
          </Link>
        </div>
      </div>
    </main>
  );
}