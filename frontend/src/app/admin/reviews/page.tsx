"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";

type ReviewStatus =
  | "pending"
  | "approved"
  | "needs_improvement"
  | "incorrect";

interface AIReview {
  id: number;
  student_id: number;
  topic_id: string;
  student_question?: string | null;
  ai_response: string;
  status: ReviewStatus;
  admin_comment?: string | null;
  created_at: string;
}

export default function AdminReviewsPage() {
  const [reviews, setReviews] = useState<AIReview[]>([]);
  const [filter, setFilter] = useState<ReviewStatus | "">("pending");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [savingId, setSavingId] = useState<number | null>(null);
  const [comments, setComments] = useState<Record<number, string>>({});

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const params = filter ? { status: filter } : {};
      const { data } = await api.get<AIReview[]>("/reviews/", { params });
      setReviews(data);
    } catch (err: any) {
      setError(err.response?.data?.message || "Failed to load reviews");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [filter]);

  const submitReview = async (id: number, status: ReviewStatus) => {
    setSavingId(id);
    try {
      await api.patch(`/reviews/${id}`, {
        status,
        admin_comment: comments[id] || null,
      });
      await load();
    } catch (err: any) {
      setError(err.response?.data?.message || "Failed to update review");
    } finally {
      setSavingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">AI Reviews</h1>
        <p className="text-slate-400 mt-2">
          Approve or flag AI explanations for quality control.
        </p>
      </div>

      <select
        value={filter}
        onChange={(e) => setFilter(e.target.value as ReviewStatus | "")}
        className="min-h-12 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3"
      >
        <option value="">All</option>
        <option value="pending">Pending</option>
        <option value="approved">Approved</option>
        <option value="needs_improvement">Needs improvement</option>
        <option value="incorrect">Incorrect</option>
      </select>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-slate-400">Loading...</p>
      ) : reviews.length === 0 ? (
        <p className="text-slate-400">No reviews found.</p>
      ) : (
        <div className="space-y-4">
          {reviews.map((r) => (
            <div
              key={r.id}
              className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 space-y-3"
            >
              <div className="flex flex-wrap gap-2 text-xs text-slate-400">
                <span>#{r.id}</span>
                <span>Student {r.student_id}</span>
                <span>{r.topic_id}</span>
                <span className="uppercase text-sky-400">{r.status}</span>
              </div>

              {r.student_question && (
                <p className="text-sm text-slate-300">
                  <span className="text-slate-500">Focus: </span>
                  {r.student_question}
                </p>
              )}

              <div className="text-slate-200 whitespace-pre-wrap text-sm leading-relaxed border border-slate-800 rounded-xl p-4 bg-slate-950/50">
                {r.ai_response}
              </div>

              {r.status === "pending" && (
                <div className="space-y-3 pt-2">
                  <textarea
                    placeholder="Optional comment"
                    value={comments[r.id] || ""}
                    onChange={(e) =>
                      setComments((prev) => ({ ...prev, [r.id]: e.target.value }))
                    }
                    className="w-full min-h-24 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 text-sm"
                  />
                  <div className="flex flex-col sm:flex-row gap-2">
                    <button
                      disabled={savingId === r.id}
                      onClick={() => submitReview(r.id, "approved")}
                      className="min-h-12 rounded-xl bg-emerald-500 text-slate-950 font-semibold px-4 py-3 disabled:opacity-60"
                    >
                      Approve
                    </button>
                    <button
                      disabled={savingId === r.id}
                      onClick={() => submitReview(r.id, "needs_improvement")}
                      className="min-h-12 rounded-xl border border-amber-500/50 text-amber-300 px-4 py-3"
                    >
                      Needs improvement
                    </button>
                    <button
                      disabled={savingId === r.id}
                      onClick={() => submitReview(r.id, "incorrect")}
                      className="min-h-12 rounded-xl border border-red-500/50 text-red-300 px-4 py-3"
                    >
                      Incorrect
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}