import "server-only";

import { cache } from "react";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import type { AuthenticatedUser } from "../types";

const backendUrl = (process.env.BACKEND_URL ?? "http://localhost:8000").replace(/\/$/, "");

async function authenticatedFetch(path: string): Promise<Response> {
  const cookieStore = await cookies();
  return fetch(`${backendUrl}${path}`, {
    headers: { cookie: cookieStore.toString() },
    cache: "no-store",
  });
}

export const getCurrentUser = cache(async (): Promise<AuthenticatedUser | null> => {
  const response = await authenticatedFetch("/auth/me");
  if (response.status === 401) {
    return null;
  }
  if (!response.ok) {
    throw new Error("Could not load the active session.");
  }
  return response.json() as Promise<AuthenticatedUser>;
});

export async function requireAuthenticatedUser(): Promise<AuthenticatedUser> {
  const user = await getCurrentUser();
  if (user === null) {
    redirect("/login");
  }
  return user;
}

export async function getUsers(): Promise<AuthenticatedUser[] | null> {
  const response = await authenticatedFetch("/users");
  if (response.status === 403) {
    return null;
  }
  if (!response.ok) {
    throw new Error("Could not load users.");
  }
  return response.json() as Promise<AuthenticatedUser[]>;
}
