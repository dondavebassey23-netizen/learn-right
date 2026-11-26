"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import type { TokenResponse } from "@/types";

export default function LoginPage() {
  const router = useRouter();
  const setUser = useAuthStore((s) => s.setUser);

  const [mode, setMode] = useState<"email" | "phone">("email");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

const redirectByRole = (role: string) => {
  if (role === "super_admin") router.push("/super-admin/pending-admins");
  else if (role === "admin") router.push("/admin/dashboard");
  else router.push("/student/dashboard");
};

  const handleEmailLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post<TokenResponse>("/auth/login/email", {
        email,
        password,
      });
      setUser(data);
      redirectByRole(data.role);
    } catch (err: any) {
      setError(err.response?.data?.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  const requestOtp = async () => {
    setLoading(true);
    setError("");
    try {
      await api.post("/auth/student/request-otp", { phone_number: phone });
      setOtpSent(true);
    } catch (err: any) {
      setError(err.response?.data?.message || "Could not send OTP");
    } finally {
      setLoading(false);
    }
  };

  const verifyOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post<TokenResponse>("/auth/student/verify-otp", {
        phone_number: phone,
        otp,
      });
      setUser(data);
      redirectByRole(data.role);
    } catch (err: any) {
      setError(err.response?.data?.message || "Invalid OTP");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="text-2xl font-bold">Log in to LearnRight</h1>
        <p className="text-slate-400 text-sm mt-1">Students</p>
      </div>

      <div className="flex rounded-lg bg-slate-900 p-1">
        <button
          type="button"
          onClick={() => setMode("email")}
          className={`flex-1 py-2 rounded-md text-sm font-medium ${
            mode === "email" ? "bg-emerald-500 text-slate-950" : "text-slate-300"
          }`}
        >
          Email
        </button>
        <button
          type="button"
          onClick={() => setMode("phone")}
          className={`flex-1 py-2 rounded-md text-sm font-medium ${
            mode === "phone" ? "bg-emerald-500 text-slate-950" : "text-slate-300"
          }`}
        >
          Phone (OTP)
        </button>
      </div>

      {error && (
        <div className="rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 text-sm px-3 py-2">
          {error}
        </div>
      )}

      {mode === "email" ? (
        <form onSubmit={handleEmailLogin} className="space-y-4">
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
          >
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>
      ) : (
        <form onSubmit={verifyOtp} className="space-y-4">
          <input
            type="tel"
            placeholder="Phone e.g. 08012345678"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          {otpSent && (
            <input
              type="text"
              placeholder="Enter OTP"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
              required
              className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
            />
          )}
          {!otpSent ? (
            <button
              type="button"
              onClick={requestOtp}
              disabled={loading || !phone}
              className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
            >
              {loading ? "Sending..." : "Send OTP"}
            </button>
          ) : (
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
            >
              {loading ? "Verifying..." : "Verify & login"}
            </button>
          )}
        </form>
      )}

      <p className="text-center text-sm text-slate-400">
        No account?{" "}
        <Link href="/signup" className="text-emerald-400 hover:underline">
          Sign up
        </Link>
      </p>
    </div>
  );
}