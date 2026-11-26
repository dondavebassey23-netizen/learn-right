"use client";


import { useEffect, useState } from "react";
import Link from "next/link";
import api from "@/lib/api";
import type { Topic } from "@/types";

export default function TopicsListPage() {
  const [topics, setTopics] = useState<Topic[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get<Topic[]>("/topics/", {
          params: { subject: "mathematics" },
        });
        setTopics(Array.isArray(data) ? data : []);
      } catch (err: any) {
        setError(
          err.response?.data?.message ||
            err.response?.data?.detail ||
            err.message ||
            "Failed to load topics"
        );
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return <p className="text-slate-400">Loading topics…</p>;
  }

  if (error) {
    return (
      <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
        {error}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Topics</h1>
        <p className="text-slate-400 mt-2">
          Open a topic to work through its lessons, then take the assessment.
        </p>
      </div>

      {topics.length === 0 ? (
        <p className="text-slate-400">No topics available yet.</p>
      ) : (
        <div className="grid gap-4">
          {topics.map((topic) => (
            <div
              key={topic.id ?? topic.topic_id}
              className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
            >
              <div>
                <h2 className="font-semibold text-lg">{topic.title}</h2>
                <p className="text-slate-400 text-sm mt-1">
                  {topic.description || "No description"}
                </p>
                <p className="text-xs text-slate-500 mt-2 capitalize">
                  {topic.difficulty} · {topic.subject}
                </p>
              </div>

              <Link
                href={`/student/topics/${encodeURIComponent(topic.topic_id)}`}
                className="min-h-12 shrink-0 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold px-4 py-3 text-center"
              >
                Open topic
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}