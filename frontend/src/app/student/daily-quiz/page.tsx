"use client";


import { useEffect, useState } from "react";
import Link from "next/link";
import api from "@/lib/api";
import type {
  AssessmentQuestion,
  DailyQuizStart,
  DailyQuizResult,
} from "@/types";

export default function DailyQuizPage() {
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [quizId, setQuizId] = useState<number | null>(null);
  const [quizDate, setQuizDate] = useState("");
  const [questions, setQuestions] = useState<AssessmentQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [result, setResult] = useState<DailyQuizResult | null>(null);

  useEffect(() => {
const start = async () => {
  try {
    const { data } = await api.post<DailyQuizStart>("/assessments/daily/start", null, {
      params: { subject: "mathematics" },
    });
    setQuizId(data.quiz_id);
    setQuizDate(data.quiz_date);
    setQuestions(data.questions);
  } catch (err: any) {
    // Make sure this correctly extracts the message from FastAPI:
    const errorMsg = 
      err.response?.data?.detail || 
      err.response?.data?.message || 
      "Could not start daily quiz";
    setError(errorMsg);
  } finally {
    setLoading(false);
  }
};
    start();
  }, []);

  const selectAnswer = (qid: string, index: number) => {
    setAnswers((prev) => ({ ...prev, [qid]: index }));
  };

  const allAnswered =
    questions.length > 0 && questions.every((q) => answers[q.id] !== undefined);

  const handleSubmit = async () => {
    if (!quizId || !allAnswered) return;
    setSubmitting(true);
    setError("");
    try {
      const { data } = await api.post<DailyQuizResult>(
        `/assessments/daily/${quizId}/submit`,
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
    return <p className="text-slate-400">Preparing today’s quiz…</p>;
  }

  if (result) {
    return (
      <div className="space-y-6 max-w-2xl">
        <h1 className="text-3xl font-bold">Daily quiz result</h1>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
          <p className="text-2xl font-bold text-emerald-400">
            {result.score_percent}%
          </p>
          <p className="text-slate-300 mt-2">
            {result.correct_count} / {result.total_questions} correct
          </p>
          <p className="text-slate-500 text-sm mt-2">Date: {result.quiz_date}</p>
        </div>
        <Link
          href="/student/dashboard"
          className="inline-flex min-h-12 items-center rounded-xl bg-emerald-500 text-slate-950 font-semibold px-5 py-3"
        >
          Back to dashboard
        </Link>
      </div>
    );
  }

return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-3xl font-bold">Daily quiz</h1>
        <p className="text-slate-400 mt-2">Short revision for today {quizDate ? `· ${quizDate}` : ""}</p>
      </div>

      {/* Error Banner with Go to Topics button */}
      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm space-y-3">
          <p>{error}</p>
          <div>
            <Link
              href="/student/topics"
              className="inline-flex min-h-10 items-center rounded-lg bg-emerald-500 text-slate-950 font-semibold px-4 py-2 text-xs hover:bg-emerald-400 transition"
            >
              Go to Topics
            </Link>
          </div>
        </div>
      )}

      {!error && (
        <>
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
            {submitting ? "Submitting…" : "Submit quiz"}
          </button>
        </>
      )}
    </div>
  );
}