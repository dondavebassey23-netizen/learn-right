"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";

interface StudentRow {
  id: number;
  full_name: string;
  email?: string | null;
  phone_number?: string | null;
  preferred_language: string;
  current_level: string;
  is_active: boolean;
}

export default function AdminStudentsPage() {
  const [students, setStudents] = useState<StudentRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get<StudentRow[]>("/students/");
        setStudents(data);
      } catch (err: any) {
        setError(err.response?.data?.message || "Failed to load students");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Students</h1>
        <p className="text-slate-400 mt-2">Registered learners on the platform.</p>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-slate-400">Loading...</p>
      ) : students.length === 0 ? (
        <p className="text-slate-400">No students yet.</p>
      ) : (
        <div className="space-y-3">
          {students.map((s) => (
            <div
              key={s.id}
              className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2"
            >
              <div>
                <p className="font-semibold">{s.full_name}</p>
                <p className="text-sm text-slate-400">
                  {s.email || s.phone_number || "No contact"} · {s.current_level}
                </p>
              </div>
              <span
                className={`text-xs px-2 py-1 rounded-lg ${
                  s.is_active
                    ? "bg-emerald-500/15 text-emerald-400"
                    : "bg-slate-700 text-slate-300"
                }`}
              >
                {s.is_active ? "Active" : "Inactive"}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}