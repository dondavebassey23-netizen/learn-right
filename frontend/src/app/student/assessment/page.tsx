"use client";



import { useEffect, useState, Suspense, useRef } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
import api from "@/lib/api";
import type {
  AssessmentQuestion,
  TopicAssessmentStart,
  TopicAssessmentResult,
} from "@/types";

function AssessmentContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const topicId = searchParams.get("topic_id") || "";

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [assessmentId, setAssessmentId] = useState<number | null>(null);
  const [questions, setQuestions] = useState<AssessmentQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [result, setResult] = useState<TopicAssessmentResult | null>(null);

  const startedRef = useRef(false);

  useEffect(() => {
    if (!topicId) {
      setError("No topic selected.");
      setLoading(false);
      return;
    }
    // Prevent double start (React Strict Mode in dev)
    if (startedRef.current) return;
    startedRef.current = true;

    const start = async () => {
      try {
        const { data } = await api.post<TopicAssessmentStart>(
          `/assessments/topic/${encodeURIComponent(topicId)}/start`
        );
        setAssessmentId(data.assessment_id);
        setQuestions(data.questions);
      } catch (err: any) {
        setError(
          err.response?.data?.message ||
            err.response?.data?.detail ||
            "Could not start assessment"
        );
      } finally {
        setLoading(false);
      }
    };

    start();
  }, [topicId]);

  const selectAnswer = (qid: string, index: number) => {
    setAnswers((prev) => ({ ...prev, [qid]: index }));
  };

  const allAnswered =
    questions.length > 0 && questions.every((q) => answers[q.id] !== undefined);

  const handleSubmit = async () => {
    if (!assessmentId || !allAnswered) return;
    setSubmitting(true);
    setError("");
    try {
      const { data } = await api.post<TopicAssessmentResult>(
        `/assessments/topic/${assessmentId}/submit`,
        { answers }
      );
      setResult(data);
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.detail ||
          "Submit failed"
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <p className="text-slate-400">Generating assessment…</p>;
  }

  if (result) {
    return (
      <div className="space-y-6 max-w-2xl">
        <h1 className="text-3xl font-bold">Assessment result</h1>
        <div
          className={`rounded-2xl border p-6 ${
            result.passed
              ? "border-emerald-500/40 bg-emerald-500/10"
              : "border-amber-500/40 bg-amber-500/10"
          }`}
        >
          <p className="text-2xl font-bold">
            {result.score_percent}%
          </p>
          <p className="text-slate-300 mt-2">
            {result.correct_count} / {result.total_questions} correct
          </p>
          <p className="mt-3 font-medium">
            {result.passed
              ? "Passed — this topic counts toward your progress."
              : "Not passed yet — review the topic and try again."}
          </p>
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <Link
            href="/student/dashboard"
            className="min-h-12 rounded-xl bg-emerald-500 text-slate-950 font-semibold px-5 py-3 text-center"
          >
            Back to dashboard
          </Link>
          <Link
            href={`/student/learn?topic_id=${encodeURIComponent(topicId)}`}
            className="min-h-12 rounded-xl border border-slate-700 px-5 py-3 text-center"
          >
            Review topic
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-3xl font-bold">Topic assessment</h1>
        <p className="text-slate-400 mt-2">
          Topic: <span className="text-slate-200">{topicId}</span>
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 text-amber-200 px-4 py-3 text-sm space-y-3">
          <p>{error}</p>
          {topicId && (
            <Link
              href={`/student/learn?topic_id=${encodeURIComponent(topicId)}`}
              className="inline-flex min-h-11 items-center text-emerald-400 hover:underline"
            >
              Go to Learn →
            </Link>
          )}
        </div>
      )}

      <div className="space-y-6">
        {questions.map((q, qi) => (
          <div
            key={q.id}
            className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 space-y-3"
          >
            <p className="font-medium">
              {qi + 1}. {q.question}
            </p>
            <div className="space-y-2">
              {q.options.map((opt, oi) => {
                const selected = answers[q.id] === oi;
                return (
                  <button
                    key={oi}
                    type="button"
                    onClick={() => selectAnswer(q.id, oi)}
                    className={`w-full text-left min-h-12 rounded-xl px-4 py-3 border text-sm ${
                      selected
                        ? "border-emerald-500 bg-emerald-500/15 text-emerald-300"
                        : "border-slate-700 text-slate-300 hover:border-slate-500"
                    }`}
                  >
                    {opt}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <button
        type="button"
        disabled={!allAnswered || submitting}
        onClick={handleSubmit}
        className="w-full sm:w-auto min-h-12 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold px-6 py-3 disabled:opacity-50"
      >
        {submitting ? "Submitting…" : "Submit assessment"}
      </button>
    </div>
  );
}

export default function AssessmentPage() {
  return (
    <Suspense fallback={<p className="text-slate-400">Loading…</p>}>
      <AssessmentContent />
    </Suspense>
  );
}