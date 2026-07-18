import Link from "next/link";

export default function NotFound() {
  return (
    <section className="mx-auto flex w-full max-w-4xl flex-col gap-4 px-6 py-16">
      <p className="text-xs uppercase tracking-[0.2em] text-secondary">Paqocha</p>
      <h1 className="text-3xl font-semibold text-white">Page not found</h1>
      <p className="text-sm text-zinc-300">
        The page you are looking for does not exist. Choose a language to
        continue.
      </p>
      <div className="flex flex-wrap gap-3">
        <Link
          href="/qu"
          className="rounded-full bg-orange-600 px-6 py-3 text-sm font-semibold text-white transition hover:brightness-110"
        >
          Runasimi
        </Link>
        <Link
          href="/es"
          className="rounded-full bg-[#E5E4DA] px-6 py-3 text-sm font-semibold text-black transition hover:brightness-95"
        >
          Espanol
        </Link>
        <Link
          href="/en"
          className="rounded-full border border-border px-6 py-3 text-sm font-semibold text-white transition hover:bg-zinc-800/70"
        >
          English
        </Link>
      </div>
    </section>
  );
}
