import Link from "next/link";

const steps = [
  "Understand the message",
  "Extract products, quantities, customer, and date",
  "Check stock and ask if anything is unclear",
  "Confirm, then update orders, inventory, and balances",
];

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-5 md:px-6">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-[var(--accent)]">Shop operations</p>
          <div className="display text-2xl font-semibold text-[var(--brand)]">DukaanFlow</div>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link href="/login" className="btn btn-secondary">Log in</Link>
          <Link href="/register" className="btn btn-accent">Start demo</Link>
        </div>
      </header>
      <section className="mx-auto grid max-w-6xl gap-8 px-5 py-8 md:px-6 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:py-14">
        <div>
          <p className="badge">AI operating layer for small businesses</p>
          <h1 className="display mt-5 text-4xl font-semibold leading-tight md:text-6xl">
            Your Business Speaks. AI Gets the Work Done.
          </h1>
          <p className="mt-5 max-w-xl text-lg text-[var(--muted)]">
            DukaanFlow turns voice notes, customer orders, stock updates, and payment messages into organized shop operations.
            Speak naturally in English, Hindi, or mixed language. Review the extracted work. Confirm before anything is saved.
          </p>
          <div className="mt-7 flex flex-wrap gap-3">
            <Link href="/login" className="btn btn-primary">Open Raj Grocery demo</Link>
            <Link href="/register" className="btn btn-secondary">Create a shop account</Link>
          </div>
          <p className="mt-4 text-sm text-[var(--muted)]">
            Demo login: owner@rajgrocery.demo / DukaanFlow123!
          </p>
        </div>
        <div className="card overflow-hidden">
          <div className="bg-[var(--sidebar)] px-6 py-4 text-white">
            <p className="text-sm font-semibold text-[var(--accent)]">Example shop instruction</p>
          </div>
          <div className="p-6">
            <p className="rounded-2xl bg-[#f6efe3] p-4 text-lg leading-relaxed">
              “Tomorrow, send 20 kilograms of rice, 10 kilograms of onions, and five boxes of cooking oil to Raj&apos;s shop.”
            </p>
            <ol className="mt-5 space-y-3">
              {steps.map((step, index) => (
                <li key={step} className="flex gap-3 text-sm text-[var(--muted)]">
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#e8eef6] text-xs font-bold text-[var(--brand)]">
                    {index + 1}
                  </span>
                  <span className="pt-1">{step}</span>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>
    </div>
  );
}
