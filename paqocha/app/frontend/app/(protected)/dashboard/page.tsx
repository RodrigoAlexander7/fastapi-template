import { LogoutButton } from "@/features/auth/components/LogoutButton";
import { getUsers, requireAuthenticatedUser } from "@/features/auth/server/session";

export default async function DashboardPage() {
  const user = await requireAuthenticatedUser();
  const users = await getUsers();

  return (
    <section className="mx-auto w-full max-w-5xl px-6 py-12">
      <div className="flex flex-wrap items-start justify-between gap-6">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-secondary">Protected area</p>
          <h1 className="mt-3 text-3xl font-semibold text-white">
            Hello{user.name ? `, ${user.name}` : ""}
          </h1>
          <p className="mt-2 text-zinc-300">{user.email} · {user.role}</p>
        </div>
        <LogoutButton />
      </div>

      <div className="mt-10 rounded-3xl border border-border bg-background-container p-6">
        <h2 className="text-xl font-semibold text-white">Users</h2>
        {users === null ? (
          <p className="mt-3 text-sm text-zinc-300">
            This test endpoint is available only to admin and superadmin accounts.
          </p>
        ) : (
          <ul className="mt-5 divide-y divide-border">
            {users.map((existingUser) => (
              <li key={existingUser.id} className="flex flex-wrap items-center justify-between gap-2 py-4 text-sm">
                <span className="font-medium text-white">{existingUser.email}</span>
                <span className="rounded-full bg-zinc-800 px-3 py-1 text-xs font-semibold text-secondary">
                  {existingUser.role}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
