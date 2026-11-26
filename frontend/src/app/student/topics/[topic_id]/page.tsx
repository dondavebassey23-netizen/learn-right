"use client";


import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import api from "@/lib/api";
import type { TopicOutline } from "@/types";

export default function TopicOutlinePage() {
  const params = useParams();
  const router = useRouter();

  const raw = params?.topic_id;
  const topicId = decodeURIComponent(
    Array.isArray(raw) ? raw[0] || "" : String(raw || "")
  );

  const [outline, setOutline] = useState<TopicOutline | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!topicId) {
      router.replace("/student/topics");
      return;
    }

    let cancelled = false;

    const load = async () => {
      setLoading(true);
      setError("");
      try {
        const { data } = await api.get<TopicOutline>(
          `/topics/${encodeURIComponent(topicId)}/outline`
        );
        if (!cancelled) setOutline(data);
      } catch (err: any) {
        console.error("Outline load failed:", err);
        if (!cancelled) {
          setError(
            err.response?.data?.message ||
              err.response?.data?.detail ||
              err.message ||
              "Failed to load topic outline"
          );
          setOutline(null);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    load();
    return () => {
      cancelled = true;
    };
  }, [topicId, router]);

  if (!topicId) {
    return <p className="text-slate-400">Redirecting…</p>;
  }

  if (loading) {
    return <p className="text-slate-400">Loading lessons…</p>;
  }

  if (error || !outline) {
    return (
      <div className="space-y-4">
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
          {error || "Topic not found"}
        </div>
        <p className="text-xs text-slate-500">topicId: {topicId}</p>
        <Link href="/student/topics" className="text-emerald-400 hover:underline">
          ← Back to topics
        </Link>
      </div>
    );
  }

  const percent =
    outline.total_required > 0
      ? Math.round((outline.completed_required / outline.total_required) * 100)
      : 0;

  return (
    <div className="space-y-6">
      <div>
        <Link
          href="/student/topics"
          className="text-sm text-slate-400 hover:text-emerald-400"
        >
          ← Topics
        </Link>
        <h1 className="text-3xl font-bold mt-2">{outline.title}</h1>
        <p className="text-slate-400 mt-2">
          Complete every lesson, then take the assessment.
        </p>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
        <div className="flex justify-between text-sm text-slate-400">
          <span>
            {outline.completed_required} / {outline.total_required} lessons
          </span>
          <span className="text-emerald-400">{percent}%</span>
        </div>
        <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
          <div
            className="h-full bg-emerald-500 transition-all"
            style={{ width: `${Math.min(percent, 100)}%` }}
          />
        </div>
      </div>

      <div className="space-y-3">
        {(outline.subtopics || []).length === 0 ? (
          <p className="text-slate-400 text-sm">
            No lessons seeded for this topic yet.
          </p>
        ) : (
          outline.subtopics.map((s, index) => {
            const done = s.status === "completed";
            return (
              <div
                key={s.subtopic_id}
                className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div>
                  <p className="font-medium">
                    <span className="text-slate-500 mr-2">{index + 1}.</span>
                    {s.title}
                  </p>
                  {s.description && (
                    <p className="text-sm text-slate-400 mt-1">{s.description}</p>
                  )}
                  <span
                    className={`inline-block mt-2 text-xs px-2 py-1 rounded-lg ${
                      done
                        ? "bg-emerald-500/15 text-emerald-400"
                        : "bg-slate-800 text-slate-400"
                    }`}
                  >
                    {done ? "Completed" : "Not done"}
                  </span>
                </div>

                <Link
                  href={
                    `/student/learn?topic_id=${encodeURIComponent(outline.topic_id)}` +
                    `&title=${encodeURIComponent(outline.title)}` +
                    `&subtopic_id=${encodeURIComponent(s.subtopic_id)}` +
                    `&subtopic_title=${encodeURIComponent(s.title)}`
                  }
                  className="min-h-12 shrink-0 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold px-4 py-3 text-center text-sm"
                >
                  {done ? "Review lesson" : "Start lesson"}
                </Link>
              </div>
            );
          })
        )}
      </div>

      <div className="rounded-2xl border border-slate-800 p-5">
        {outline.assessment_unlocked ? (
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="font-semibold text-emerald-400">
                Assessment unlocked
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                You’ve finished the lessons. Take the end-of-topic assessment.
              </p>
            </div>
            <Link
              href={`/student/assessment?topic_id=${encodeURIComponent(
                outline.topic_id
              )}`}
              className="min-h-12 rounded-xl bg-sky-500 text-slate-950 font-semibold px-5 py-3 text-center"
            >
              Take assessment
            </Link>
          </div>
        ) : (
          <div>
            <h2 className="font-semibold text-slate-300">Assessment locked</h2>
            <p className="text-sm text-slate-500 mt-1">
              Complete all {outline.total_required} lessons to unlock the
              assessment.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}