"use client";


import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import { useRequireAuth } from "@/hooks/useRequireAuth";

interface AdminUser {
  id: number;
  full_name: string;
  email?: string | null;
  phone_number?: string | null;
  approval_status: "pending" | "approved" | "rejected";
  is_active: boolean;
  created_at: string;
}

type Filter = "all" | "pending" | "approved" | "rejected";

export default function SuperAdminAdminsPage() {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const { ready } = useRequireAuth(["super_admin"]);

  const [admins, setAdmins] = useState<AdminUser[]>([]);
  const [filter, setFilter] = useState<Filter>("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get<AdminUser[]>("/auth/admin/all");
      setAdmins(data);
    } catch (err: any) {
      setError(err.response?.data?.message || "Failed to load admins");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (ready) load();
  }, [ready]);

  const filtered = useMemo(() => {
    if (filter === "all") return admins;
    return admins.filter((a) => a.approval_status === filter);
  }, [admins, filter]);

  const counts = useMemo(() => {
    return {
      all: admins.length,
      pending: admins.filter((a) => a.approval_status === "pending").length,
      approved: admins.filter((a) => a.approval_status === "approved").length,
      rejected: admins.filter((a) => a.approval_status === "rejected").length,
    };
  }, [admins]);

  const approve = async (adminId: number) => {
    setBusyId(adminId);
    try {
      await api.post("/auth/admin/approve", { admin_id: adminId, approve: true });
      await load();
    } catch (err: any) {
      setError(err.response?.data?.message || "Approve failed");
    } finally {
      setBusyId(null);
    }
  };

  const reject = async (adminId: number) => {
    setBusyId(adminId);
    try {
      await api.post("/auth/admin/approve", { admin_id: adminId, approve: false });
      await load();
    } catch (err: any) {
      setError(err.response?.data?.message || "Reject failed");
    } finally {
      setBusyId(null);
    }
  };

  const revoke = async (adminId: number) => {
    if (!confirm("Revoke this admin? They will lose access immediately.")) return;
    setBusyId(adminId);
    try {
      await api.post("/auth/admin/revoke", { admin_id: adminId });
      await load();
    } catch (err: any) {
      setError(err.response?.data?.message || "Revoke failed");
    } finally {
      setBusyId(null);
    }
  };

  const reactivate = async (adminId: number) => {
    setBusyId(adminId);
    try {
      await api.post("/auth/admin/reactivate", { admin_id: adminId });
      await load();
    } catch (err: any) {
      setError(err.response?.data?.message || "Reactivate failed");
    } finally {
      setBusyId(null);
    }
  };

  if (!ready) {
    return (
      <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center">
        <p className="text-slate-400">Loading...</p>
      </div>
    );
  }

  const statusStyle = (status: string) => {
    if (status === "approved") return "bg-emerald-500/15 text-emerald-400";
    if (status === "pending") return "bg-amber-500/15 text-amber-300";
    return "bg-red-500/15 text-red-300";
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <header className="border-b border-slate-800 px-4 py-4 flex justify-between items-center max-w-5xl mx-auto">
        <h1 className="font-bold text-violet-400">Super Admin</h1>
        <button
          onClick={() => {
            logout();
            router.push("/login");
          }}
          className="min-h-11 rounded-xl border border-slate-700 px-4 text-sm"
        >
          Log out
        </button>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-8 space-y-6">
        <div>
          <h2 className="text-3xl font-bold">Admins</h2>
          <p className="text-slate-400 mt-2">
            Approve, reject, or revoke admin accounts.
          </p>
          {user?.email && (
            <p className="text-xs text-slate-500 mt-1">Signed in as {user.email}</p>
          )}
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-2">
          {(
            [
              ["all", "All"],
              ["pending", "Pending"],
              ["approved", "Approved"],
              ["rejected", "Rejected"],
            ] as const
          ).map(([key, label]) => (
            <button
              key={key}
              onClick={() => setFilter(key)}
              className={`min-h-11 rounded-xl px-4 text-sm border ${
                filter === key
                  ? "border-violet-400 bg-violet-500/15 text-violet-300"
                  : "border-slate-700 text-slate-400"
              }`}
            >
              {label} ({counts[key]})
            </button>
          ))}
        </div>

        {error && (
          <div className="rounded-xl border border-red-500/30 bg-red-500/10 text-red-300 px-4 py-3 text-sm">
            {error}
          </div>
        )}

        {loading ? (
          <p className="text-slate-400">Loading...</p>
        ) : filtered.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-700 p-8 text-center text-slate-400 text-sm">
            No admins in this filter.
          </div>
        ) : (
          <div className="space-y-3">
            {filtered.map((a) => (
              <div
                key={a.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5 flex flex-col gap-4"
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div>
                    <p className="font-semibold">{a.full_name}</p>
                    <p className="text-sm text-slate-400">{a.email}</p>
                    {a.phone_number && (
                      <p className="text-xs text-slate-500 mt-1">{a.phone_number}</p>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-2 items-center">
                    <span
                      className={`text-xs px-2 py-1 rounded-lg capitalize ${statusStyle(
                        a.approval_status
                      )}`}
                    >
                      {a.approval_status}
                    </span>
                    <span
                      className={`text-xs px-2 py-1 rounded-lg ${
                        a.is_active
                          ? "bg-slate-700 text-slate-200"
                          : "bg-slate-800 text-slate-500"
                      }`}
                    >
                      {a.is_active ? "Active" : "Inactive"}
                    </span>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row gap-2">
                  {a.approval_status === "pending" && (
                    <>
                      <button
                        disabled={busyId === a.id}
                        onClick={() => approve(a.id)}
                        className="min-h-12 rounded-xl bg-emerald-500 text-slate-950 font-semibold px-4 py-3 disabled:opacity-60"
                      >
                        Approve
                      </button>
                      <button
                        disabled={busyId === a.id}
                        onClick={() => reject(a.id)}
                        className="min-h-12 rounded-xl border border-red-500/50 text-red-300 px-4 py-3 disabled:opacity-60"
                      >
                        Reject
                      </button>
                    </>
                  )}

                  {a.approval_status === "approved" && a.is_active && (
                    <button
                      disabled={busyId === a.id}
                      onClick={() => revoke(a.id)}
                      className="min-h-12 rounded-xl border border-amber-500/50 text-amber-300 px-4 py-3 disabled:opacity-60"
                    >
                      Revoke access
                    </button>
                  )}

                  {(a.approval_status === "rejected" || !a.is_active) && (
                    <button
                      disabled={busyId === a.id}
                      onClick={() => reactivate(a.id)}
                      className="min-h-12 rounded-xl bg-sky-500 text-slate-950 font-semibold px-4 py-3 disabled:opacity-60"
                    >
                      Reactivate
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}