import Link from "next/link";

export function AuthFrame({ children }: { children: React.ReactNode }) {
  return (
    <div className="mx-auto grid min-h-screen max-w-6xl items-center gap-8 px-4 py-10 lg:grid-cols-[1.05fr_0.95fr]">
      <section className="hidden rounded-[2rem] bg-[var(--sidebar)] p-10 text-white shadow-[var(--shadow)] lg:block">
        <Link href="/" className="text-sm font-semibold tracking-[0.18em] text-[var(--accent)] uppercase">
          DukaanFlow
        </Link>
        <h1 className="display mt-6 text-4xl font-semibold leading-tight">Your Business Speaks. AI Gets the Work Done.</h1>
        <p className="mt-4 max-w-md text-base text-[var(--sidebar-muted)]">
          Open the Raj Grocery demo, review extracted shop work, and confirm before anything is saved.
        </p>
        <p className="mt-8 rounded-2xl bg-white/8 px-4 py-3 text-sm text-white/90">
          Demo login: owner@rajgrocery.demo / DukaanFlow123!
        </p>
      </section>
      <div>{children}</div>
    </div>
  );
}
