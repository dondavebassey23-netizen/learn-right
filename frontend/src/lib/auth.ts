import Cookies from "js-cookie";
import type { TokenResponse } from "@/types";

const TOKEN_KEY = "learnright_token";
const USER_KEY = "learnright_user";

export function saveAuth(data: TokenResponse) {
  Cookies.set(TOKEN_KEY, data.access_token, { expires: 7 });
  Cookies.set(USER_KEY, JSON.stringify(data), { expires: 7 });
}

export function getToken(): string | undefined {
  return Cookies.get(TOKEN_KEY);
}

export function getUser(): TokenResponse | null {
  const raw = Cookies.get(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as TokenResponse;
  } catch {
    return null;
  }
}

export function clearAuth() {
  Cookies.remove(TOKEN_KEY);
  Cookies.remove(USER_KEY);
}