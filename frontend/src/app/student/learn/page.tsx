"use client";

import { useEffect, useState, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import type { Topic } from "@/types";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

function LearnContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { user, hydrate } = useAuthStore();

  const [topics, setTopics] = useState<Topic[]>([]);
  const [topicId, setTopicId] = useState("");
  const [topicTitle, setTopicTitle] = useState("");
  const [subtopicId, setSubtopicId] = useState("");
  const [subtopicTitle, setSubtopicTitle] = useState("");
  const [concept, setConcept] = useState("");
  const [explanation, setExplanation] = useState("");
  const [loading, setLoading] = useState(false);
  const [completing, setCompleting] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [error, setError] = useState("");
  const [studentId, setStudentId] = useState<number | null>(null);

  const isLessonMode = Boolean(subtopicId && subtopicTitle);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    const qId = searchParams.get("topic_id");
    const qTitle = searchParams.get("title");
    const qSubId = searchParams.get("subtopic_id");
    const qSubTitle = searchParams.get("subtopic_title");

    if (qId) setTopicId(qId);
    if (qTitle) setTopicTitle(qTitle);
    if (qSubId) setSubtopicId(qSubId);
    if (qSubTitle) setSubtopicTitle(qSubTitle);
  }, [searchParams]);

  useEffect(() => {
    if (isLessonMode) return; // no need to load all topics in lesson mode
    api
      .get<Topic[]>("/topics/")
      .then((res) => setTopics(res.data))
      .catch(() => {});
  }, [isLessonMode]);

  useEffect(() => {
    const loadProfile = async () => {
      if (!user) return;
      try {
        const { data } = await api.get("/students/me");
        setStudentId(data.id);
      } catch {
        // ignore
      }
    };
    loadProfile();
  }, [user]);

  const handleTopicChange = (value: string) => {
    setTopicId(value);
    const found = topics.find((t) => t.topic_id === value);
    setTopicTitle(found?.title || "");
  };

  const generateExplanation = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setExplanation("");
    setCompleted(false);

    if (!studentId) {
      setError("Please log in as a student first.");
      setLoading(false);
      return;
    }
    if (!topicId || !topicTitle) {
      setError("Please select a topic.");
      setLoading(false);
      return;
    }

    try {
      const { data } = await api.post("/learning/explain", {
        student_id: studentId,
        topic_id: topicId,
        topic_title: topicTitle,
        concept: concept || null,
        subtopic_id: subtopicId || null,
        subtopic_title: subtopicTitle || null,
      });
      setExplanation(data.explanation);
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.detail ||
          err.message ||
          "Failed to generate explanation"
      );
    } finally {
      setLoading(false);
    }
  };

  const markComplete = async () => {
    if (!topicId || !subtopicId) return;
    setCompleting(true);
    setError("");
    try {
      await api.post(
        `/topics/${encodeURIComponent(topicId)}/subtopics/${encodeURIComponent(
          subtopicId
        )}/complete`
      );
      setCompleted(true);
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.detail ||
          err.message ||
          "Could not mark lesson complete"
      );
    } finally {
      setCompleting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        {isLessonMode && topicId && (
          <Link
            href={`/student/topics/${encodeURIComponent(topicId)}`}
            className="text-sm text-slate-400 hover:text-emerald-400"
          >
            ← Back to topic outline
          </Link>
        )}

        <h1 className="text-3xl font-bold mt-2">
          {isLessonMode ? subtopicTitle : "Learn"}
        </h1>

        {isLessonMode ? (
          <p className="text-slate-400 mt-2">
            Topic: <span className="text-slate-300">{topicTitle}</span>
            <br />
            Read the lesson, then mark it complete when you understand it.
          </p>
        ) : (
          <p className="text-slate-400 mt-2">
            Get a clear, step-by-step explanation from the AI tutor.
          </p>
        )}
      </div>

      <form onSubmit={generateExplanation} className="space-y-4">
        {!isLessonMode && (
          <div>
            <label className="block text-sm text-slate-400 mb-1">Topic</label>
            <select
              value={topicId}
              onChange={(e) => handleTopicChange(e.target.value)}
              className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
            >
              <option value="">Select a topic</option>
              {topics.map((t) => (
                <option key={t.topic_id} value={t.topic_id}>
                  {t.title}
                </option>
              ))}
            </select>
          </div>
        )}

        <div>
          <label className="block text-sm text-slate-400 mb-1">
            Focus (optional)
          </label>
          <input
            type="text"
            placeholder="e.g. I don't understand the second step"
            value={concept}
            onChange={(e) => setConcept(e.target.value)}
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="min-h-12 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold px-5 py-3 disabled:opacity-60"
        >
          {loading ? "Generating lesson…" : "Explain this lesson"}
        </button>
      </form>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      {explanation && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6 space-y-4">
          <h2 className="font-semibold text-emerald-400">Lesson explanation</h2>
          <div className="prose prose-invert max-w-none space-y-4 text-slate-300">
            <ReactMarkdown
              remarkPlugins={[remarkMath]}
              rehypePlugins={[rehypeKatex]}
            >
              {explanation}
            </ReactMarkdown>
          </div>

          {isLessonMode && (
            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              <button
                type="button"
                onClick={markComplete}
                disabled={completing || completed}
                className="min-h-12 rounded-xl bg-sky-500 hover:bg-sky-600 text-slate-950 font-semibold px-5 py-3 disabled:opacity-60"
              >
                {completed
                  ? "Lesson completed ✓"
                  : completing
                    ? "Saving…"
                    : "Mark lesson complete"}
              </button>

              {completed && (
                <button
                  type="button"
                  onClick={() =>
                    router.push(
                      `/student/topics/${encodeURIComponent(topicId)}`
                    )
                  }
                  className="min-h-12 rounded-xl border border-slate-600 px-5 py-3"
                >
                  Back to outline
                </button>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function LearnPage() {
  return (
    <Suspense
      fallback={<p className="text-slate-400">Loading learning page...</p>}
    >
      <LearnContent />
    </Suspense>
  );
}