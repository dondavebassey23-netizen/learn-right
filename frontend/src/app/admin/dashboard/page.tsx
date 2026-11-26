"use client";


import { useEffect, useState } from "react";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";

interface StudentRow {
  id: number;
  full_name: string;
  is_active: boolean;
}

interface AIReview {
  id: number;
  student_id: number;
  topic_id: string;
  ai_response: string;
  status: string;
  created_at: string;
}

export default function AdminDashboardPage() {
  const { user, hydrate } = useAuthStore();

  const [students, setStudents] = useState<StudentRow[]>([]);
  const [reviews, setReviews] = useState<AIReview[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
 

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError("");
      try {
        const [studentsRes, reviewsRes, pendingRes] = await Promise.all([
          api.get<StudentRow[]>("/students/"),
          api.get<AIReview[]>("/reviews/"),
          api.get<AIReview[]>("/reviews/", { params: { status: "pending" } }),
        ]);

        setStudents(studentsRes.data);
        // Keep full list for "recent", prefer pending count from pendingRes
        setReviews(reviewsRes.data);

        
      } catch (err: any) {
        setError(
          err.response?.data?.message ||
            err.message ||
            "Failed to load dashboard data. Check login role and API connection."
        );
      } finally {
        setLoading(false);
      }
    };

    load();
  }, []);

  const activeStudents = students.filter((s) => s.is_active).length;
  const pendingReviews = reviews.filter((r) => r.status === "pending").length;
  const approvedReviews = reviews.filter((r) => r.status === "approved").length;
  const recentReviews = [...reviews]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    )
    .slice(0, 5);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <p className="text-slate-400 mt-2">
          Welcome{user?.full_name ? `, ${user.full_name}` : ""}. Monitor
          students and review AI explanations (Mathematics MVP).
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <StatCard
          label="Students"
          value={loading ? "—" : String(students.length)}
          hint={`${activeStudents} active`}
        />
        <StatCard
          label="Pending reviews"
          value={loading ? "—" : String(pendingReviews)}
          hint="Needs your check"
          accent="amber"
        />
        <StatCard
          label="Approved"
          value={loading ? "—" : String(approvedReviews)}
          hint="Quality passed"
          accent="emerald"
        />
        <StatCard
          label="All reviews"
          value={loading ? "—" : String(reviews.length)}
          hint="Total logged"
        />
      </div>

      {/* Quick actions */}
      <div className="grid sm:grid-cols-2 gap-4">
        <Link
          href="/admin/reviews"
          className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 min-h-[120px] hover:border-sky-500/50 transition active:scale-[0.99]"
        >
          <h2 className="text-lg font-semibold text-sky-400">Review AI answers</h2>
          <p className="text-slate-400 text-sm mt-2">
            {pendingReviews > 0
              ? `${pendingReviews} explanation(s) waiting for review.`
              : "No pending items — check older reviews anytime."}
          </p>
        </Link>

        <Link
          href="/admin/students"
          className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 min-h-[120px] hover:border-sky-500/50 transition active:scale-[0.99]"
        >
          <h2 className="text-lg font-semibold text-sky-400">View students</h2>
          <p className="text-slate-400 text-sm mt-2">
            See who has signed up and whether their accounts are active.
          </p>
        </Link>
      </div>

      {/* Recent reviews */}
      <section className="space-y-4">
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-xl font-semibold">Recent AI responses</h2>
          <Link
            href="/admin/reviews"
            className="text-sm text-sky-400 hover:underline"
          >
            View all
          </Link>
        </div>

        {loading ? (
          <p className="text-slate-400 text-sm">Loading...</p>
        ) : recentReviews.length === 0 ? (
          <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-6 text-slate-400 text-sm">
            No AI reviews yet. When students use{" "}
            <span className="text-slate-200">Learn</span>, responses can appear
            here for quality checks.
          </div>
        ) : (
          <div className="space-y-3">
            {recentReviews.map((r) => (
              <div
                key={r.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 space-y-2"
              >
                <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400">
                  <span className="uppercase tracking-wide text-sky-400">
                    {r.status}
                  </span>
                  <span>·</span>
                  <span>{r.topic_id}</span>
                  <span>·</span>
                  <span>Student #{r.student_id}</span>
                </div>
                <p className="text-sm text-slate-300 line-clamp-3 whitespace-pre-wrap">
                  {r.ai_response}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function StatCard({
  label,
  value,
  hint,
  accent = "sky",
}: {
  label: string;
  value: string;
  hint: string;
  accent?: "sky" | "amber" | "emerald";
}) {
  const valueColor =
    accent === "amber"
      ? "text-amber-300"
      : accent === "emerald"
        ? "text-emerald-400"
        : "text-sky-400";

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 min-h-[100px]">
      <p className="text-xs text-slate-400 uppercase tracking-wide">{label}</p>
      <p className={`text-3xl font-bold mt-2 ${valueColor}`}>{value}</p>
      <p className="text-xs text-slate-500 mt-1">{hint}</p>
    </div>
  );
}