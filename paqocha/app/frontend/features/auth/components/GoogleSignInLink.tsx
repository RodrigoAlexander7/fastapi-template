const apiUrl = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

export function GoogleSignInLink() {
  return (
    <a
      href={`${apiUrl}/auth/google/login`}
      className="mt-8 flex w-full items-center justify-center rounded-full bg-primary px-5 py-3 text-sm font-bold text-black transition hover:brightness-110"
    >
      Continue with Google
    </a>
  );
}
