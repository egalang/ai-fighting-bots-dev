const API_BASE = "/api";

function authHeaders(): Record<string, string> {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function apiFetch(
  path: string,
  options: RequestInit = {},
): Promise<Response> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...authHeaders(),
    ...(options.headers as Record<string, string> ?? {}),
  };
  return fetch(`${API_BASE}${path}`, { ...options, headers });
}

export async function login(username: string, password: string) {
  const resp = await apiFetch("/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  if (!resp.ok) throw new Error("Login failed");
  const data = await resp.json();
  localStorage.setItem("token", data.access_token);
  return data;
}

export async function register(
  username: string,
  email: string,
  password: string,
) {
  const resp = await apiFetch("/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, email, password }),
  });
  if (!resp.ok) throw new Error("Registration failed");
  return resp.json();
}

export function logout() {
  localStorage.removeItem("token");
}

export function isLoggedIn(): boolean {
  return localStorage.getItem("token") !== null;
}
