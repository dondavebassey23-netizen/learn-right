"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import type { TokenResponse } from "@/types";

type Mode = "email" | "phone";

export default function SignupPage() {
  const router = useRouter();
  const setUser = useAuthStore((s) => s.setUser);

  const [mode, setMode] = useState<Mode>("email");

  // Shared
  const [fullName, setFullName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  // Email flow
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [emailOtp, setEmailOtp] = useState("");
  const [emailOtpSent, setEmailOtpSent] = useState(false);

  // Phone flow
  const [phone, setPhone] = useState("");
  const [phoneOtp, setPhoneOtp] = useState("");
  const [phoneOtpSent, setPhoneOtpSent] = useState(false);

  const redirectByRole = (role: string) => {
    if (role === "super_admin") router.push("/super-admin/pending-admins");
    else if (role === "admin") router.push("/admin/dashboard");
    else router.push("/student/dashboard");
  };

  // ---------- EMAIL SIGNUP ----------
  const handleEmailSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");

    try {
      const { data } = await api.post("/auth/student/signup/email", {
        full_name: fullName,
        email,
        password,
        preferred_language: "english",
      });

      setEmailOtpSent(true);
      setInfo(
        data.message ||
          "Account created. Enter the OTP sent to your email (check server logs in development)."
      );
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.detail ||
          "Signup failed"
      );
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyEmailOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const { data } = await api.post<TokenResponse>("/auth/email/verify-otp", {
        email,
        otp: emailOtp,
      });
      setUser(data);
      redirectByRole(data.role);
    } catch (err: any) {
      setError(err.response?.data?.message || "Invalid or expired OTP");
    } finally {
      setLoading(false);
    }
  };

  const resendEmailOtp = async () => {
    setLoading(true);
    setError("");
    try {
      await api.post("/auth/email/request-otp", { email });
      setInfo("A new OTP has been sent to your email.");
    } catch (err: any) {
      setError(err.response?.data?.message || "Could not resend OTP");
    } finally {
      setLoading(false);
    }
  };

  // ---------- PHONE SIGNUP ----------
  const handlePhoneSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setInfo("");

    try {
      const { data } = await api.post("/auth/student/signup/phone", {
        full_name: fullName,
        phone_number: phone,
        preferred_language: "english",
      });

      setPhoneOtpSent(true);
      setInfo(
        data.message ||
          "Account created. Enter the OTP (check server logs in development)."
      );
    } catch (err: any) {
      setError(err.response?.data?.message || "Signup failed");
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyPhoneOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const { data } = await api.post<TokenResponse>("/auth/student/verify-otp", {
        phone_number: phone,
        otp: phoneOtp,
      });
      setUser(data);
      redirectByRole(data.role);
    } catch (err: any) {
      setError(err.response?.data?.message || "Invalid or expired OTP");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="text-2xl font-bold">Create your account</h1>
        <p className="text-slate-400 text-sm mt-1">
          Join LearnRight as a student
        </p>
      </div>

      {/* Mode switch */}
      <div className="flex rounded-lg bg-slate-900 p-1">
        <button
          type="button"
          onClick={() => {
            setMode("email");
            setError("");
            setInfo("");
          }}
          className={`flex-1 py-2 rounded-md text-sm font-medium ${
            mode === "email"
              ? "bg-emerald-500 text-slate-950"
              : "text-slate-300"
          }`}
        >
          Email
        </button>
        <button
          type="button"
          onClick={() => {
            setMode("phone");
            setError("");
            setInfo("");
          }}
          className={`flex-1 py-2 rounded-md text-sm font-medium ${
            mode === "phone"
              ? "bg-emerald-500 text-slate-950"
              : "text-slate-300"
          }`}
        >
          Phone
        </button>
      </div>

      {error && (
        <div className="rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 text-sm px-3 py-2">
          {error}
        </div>
      )}

      {info && (
        <div className="rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-sm px-3 py-2">
          {info}
        </div>
      )}

      {/* EMAIL FLOW */}
      {mode === "email" && !emailOtpSent && (
        <form onSubmit={handleEmailSignup} className="space-y-4">
          <input
            type="text"
            placeholder="Full name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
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
            placeholder="Password (min 8 characters)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={8}
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
          >
            {loading ? "Creating account..." : "Sign up with email"}
          </button>
        </form>
      )}

      {mode === "email" && emailOtpSent && (
        <form onSubmit={handleVerifyEmailOtp} className="space-y-4">
          <p className="text-sm text-slate-400">
            We sent a code to <span className="text-white">{email}</span>
          </p>
          <input
            type="text"
            placeholder="Enter email OTP"
            value={emailOtp}
            onChange={(e) => setEmailOtp(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
          >
            {loading ? "Verifying..." : "Verify email & continue"}
          </button>
          <button
            type="button"
            onClick={resendEmailOtp}
            disabled={loading}
            className="w-full text-sm text-slate-400 hover:text-emerald-400"
          >
            Resend OTP
          </button>
        </form>
      )}

      {/* PHONE FLOW */}
      {mode === "phone" && !phoneOtpSent && (
        <form onSubmit={handlePhoneSignup} className="space-y-4">
          <input
            type="text"
            placeholder="Full name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <input
            type="tel"
            placeholder="Phone e.g. 08012345678"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
          >
            {loading ? "Creating account..." : "Sign up with phone"}
          </button>
        </form>
      )}

      {mode === "phone" && phoneOtpSent && (
        <form onSubmit={handleVerifyPhoneOtp} className="space-y-4">
          <p className="text-sm text-slate-400">
            Enter the OTP for <span className="text-white">{phone}</span>
          </p>
          <input
            type="text"
            placeholder="Enter phone OTP"
            value={phoneOtp}
            onChange={(e) => setPhoneOtp(e.target.value)}
            required
            className="w-full rounded-xl bg-slate-900 border border-slate-700 px-4 py-3 outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-semibold py-3 disabled:opacity-60"
          >
            {loading ? "Verifying..." : "Verify phone & continue"}
          </button>
        </form>
      )}

      <p className="text-center text-sm text-slate-400">
        Already have an account?{" "}
        <Link href="/login" className="text-emerald-400 hover:underline">
          Log in
        </Link>
      </p>
    </div>
  );
}