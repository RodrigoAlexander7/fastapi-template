import { GoogleSignInLink } from "@/features/auth/components/GoogleSignInLink";

export default function LoginPage() {
  return (
    <section className="mx-auto flex min-h-full w-full max-w-md items-center px-6 py-16">
      <div className="w-full rounded-3xl border border-border bg-background-container p-8 shadow-2xl">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-secondary">Paqocha</p>
        <h1 className="mt-4 text-3xl font-semibold text-white">Welcome back</h1>
        <p className="mt-3 text-sm leading-6 text-zinc-300">
          Sign in with your Google account to continue learning Quechua.
        </p>
        <GoogleSignInLink />
      </div>
    </section>
  );
}
