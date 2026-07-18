"use client";

const apiUrl = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

export function LogoutButton() {
  async function logout() {
    await fetch(`${apiUrl}/auth/logout`, { method: "POST", credentials: "include" });
    window.location.assign("/login");
  }

  return (
    <button
      type="button"
      onClick={logout}
      className="rounded-full border border-border px-4 py-2 text-sm font-semibold text-white transition hover:bg-zinc-800"
    >
      Sign out
    </button>
  );
}
