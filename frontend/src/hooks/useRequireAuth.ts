"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/auth-store";
import type { UserRole } from "@/types";

export function useRequireAuth(allowedRoles: UserRole[]) {
  const router = useRouter();
  const { user, hydrate } = useAuthStore();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  useEffect(() => {
    // Wait one tick for hydrate from cookies
    const timer = setTimeout(() => {
      if (!user) {
        router.replace("/login");
        return;
      }

      if (!allowedRoles.includes(user.role)) {
        if (user.role === "super_admin") {
          router.replace("/super-admin/pending-admins");
        } else if (user.role === "admin") {
          router.replace("/admin/dashboard");
        } else {
          router.replace("/student/dashboard");
        }
        return;
      }

      setReady(true);
    }, 0);

    return () => clearTimeout(timer);
  }, [user, allowedRoles, router]);

  return { user, ready };
}