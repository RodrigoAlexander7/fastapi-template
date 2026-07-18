import { requireAuthenticatedUser } from "@/features/auth/server/session";

export default async function ProtectedLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  await requireAuthenticatedUser();
  return children;
}
