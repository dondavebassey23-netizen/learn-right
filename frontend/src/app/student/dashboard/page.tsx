"use client";


import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/auth-store";
import api from "@/lib/api";
import type { SubjectProgressSummary } from "@/types";

export default function StudentDashboardPage() {
  const { user, hydrate } = useAuthStore();
  const [progress, setProgress] = useState<SubjectProgressSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get<SubjectProgressSummary>(
          "/progress/summary",
          { params: { subject: "mathematics" } }
        );
        setProgress(data);
      } catch (err: any) {
        setError(err.response?.data?.message || "Could not load progress");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const percent = progress?.percent_complete ?? 0;
  const remaining = progress
    ? progress.total_topics - progress.completed_topics
    : 0;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">
          Welcome{user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""}
        </h1>
        <p className="text-slate-400 mt-2">
          Continue learning Mathematics at your own pace.
        </p>
      </div>

      {/* Progress card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 space-y-4">
        <div className="flex items-center justify-between gap-3">
          <h2 className="font-semibold text-emerald-400">Your progress</h2>
          {!loading && progress && (
            <span className="text-sm text-slate-400">
              {progress.completed_topics} / {progress.total_topics} topics
            </span>
          )}
        </div>

        {loading ? (
          <p className="text-slate-500 text-sm">Loading progress...</p>
        ) : error ? (
          <p className="text-red-300 text-sm">{error}</p>
        ) : progress ? (
          <>
            <div className="h-3 w-full rounded-full bg-slate-800 overflow-hidden">
              <div
                className="h-full rounded-full bg-emerald-500 transition-all duration-500"
                style={{ width: `${Math.min(percent, 100)}%` }}
              />
            </div>
            <div className="flex flex-wrap gap-3 text-sm text-slate-400">
              <span className="text-emerald-400 font-medium">{percent}% complete</span>
              <span>·</span>
              <span>{progress.completed_topics} done</span>
              <span>·</span>
              <span>{progress.in_progress_topics} started</span>
              <span>·</span>
              <span>{remaining} not started</span>
            </div>
          </>
        ) : null}
      </div>

      <div className="grid sm:grid-cols-2 gap-4">
        <Link
          href="/student/topics"
          className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 min-h-[120px] hover:border-emerald-500/50 transition"
        >
          <h2 className="text-lg font-semibold text-emerald-400">Browse Topics</h2>
          <p className="text-slate-400 text-sm mt-2">
            See available Mathematics topics and pick what to learn next.
          </p>
        </Link>

        <Link
          href="/student/learn"
          className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 min-h-[120px] hover:border-emerald-500/50 transition"
        >
          <h2 className="text-lg font-semibold text-emerald-400">Start Learning</h2>
          <p className="text-slate-400 text-sm mt-2">
            Get a personalized AI explanation for any topic.
          </p>
        </Link>

        <Link
          href="/student/daily-quiz"
          className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 min-h-[120px] hover:border-emerald-500/50 transition"
        >
          <h2 className="text-lg font-semibold text-emerald-400">Daily quiz</h2>
          <p className="text-slate-400 text-sm mt-2">
            Quick revision to check what you’ve learned today.
          </p>
        </Link>
      </div>
    </div>
  );
}