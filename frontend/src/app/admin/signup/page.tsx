"use client";

import { useState } from "react";
import Link from "next/link";
import api from "@/lib/api";

export default function AdminSignupPage() {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [phone, setPhone] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const payload: Record<string, string> = {
        full_name: fullName,
        email,
        password,
      };
      if (phone.trim()) {
        payload.phone_number = phone.trim();
      }

      const { data } = await api.post("/auth/admin/signup", payload);

      setSuccess(
        data.message ||
          "Admin account created. Please wait for Super Admin approval before logging in."
      );
      setFullName("");
      setEmail("");
      setPassword("");
      setPhone("");
    } catch (err: any) {
      const msg =
        err.response?.data?.message ||
        (typeof err.response?.data?.detail === "string"
          ? err.response.data.detail
          : null) ||
        "Could not create admin account";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <p className="text-sky-400 text-sm font-medium mb-1">Admin access</p>
          <h1 className="text-2xl font-bold">Request admin account</h1>
          <p className="text-slate-400 text-sm mt-2">
            For teachers and reviewers only. Your account must be approved by a
            Super Admin before you can log in.
          </p>
        </div>

        {error && (
          <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 text-sm px-4 py-3">
            {error}
          </div>
        )}

        {success && (
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-sm px-4 py-3 space-y-3">
            <p>{success}</p>
            <Link
              href="/login"
              className="inline-flex min-h-11 items-center text-emerald-400 hover:underline"
            >
              Go to login →
            </Link>
          </div>
        )}

        {!success && (
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="text"
              placeholder="Full name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
              className="w-full min-h-12 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 text-base outline-none focus:border-sky-500"
            />
            <input
              type="email"
              placeholder="Work email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full min-h-12 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 text-base outline-none focus:border-sky-500"
            />
            <input
              type="password"
              placeholder="Password (min 8 characters)"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
              className="w-full min-h-12 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 text-base outline-none focus:border-sky-500"
            />
            <input
              type="tel"
              placeholder="Phone (optional)"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="w-full min-h-12 rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 text-base outline-none focus:border-sky-500"
            />

            <button
              type="submit"
              disabled={loading}
              className="w-full min-h-12 rounded-xl bg-sky-500 hover:bg-sky-600 text-slate-950 font-semibold py-3 text-base disabled:opacity-60"
            >
              {loading ? "Submitting..." : "Request admin access"}
            </button>
          </form>
        )}

        <p className="text-center text-sm text-slate-400">
          Already approved?{" "}
          <Link href="/login" className="text-sky-400 hover:underline">
            Log in
          </Link>
        </p>

        <p className="text-center text-xs text-slate-600">
          Student?{" "}
          <Link href="/signup" className="text-slate-500 hover:text-slate-300">
            Create a student account
          </Link>
        </p>
      </div>
    </div>
  );
}