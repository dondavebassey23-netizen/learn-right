"use client";

import { create } from "zustand";
import type { TokenResponse } from "@/types";
import { saveAuth, clearAuth, getUser } from "@/lib/auth";

interface AuthState {
  user: TokenResponse | null;
  setUser: (data: TokenResponse) => void;
  logout: () => void;
  hydrate: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,

  setUser: (data) => {
    saveAuth(data);
    set({ user: data });
  },

  logout: () => {
    clearAuth();
    set({ user: null });
  },

  hydrate: () => {
    const user = getUser();
    set({ user });
  },
}));