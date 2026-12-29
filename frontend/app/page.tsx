import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="text-xl font-bold text-[var(--brand)]">DukaanFlow</div>
        <div className="flex gap-3">
          <Link href="/login" className="btn btn-secondary">Log in</Link>
          <Link href="/register" className="btn btn-primary">Start demo</Link>
        </div>
      </header>
      <section className="mx-auto grid max-w-6xl gap-10 px-6 py-12 lg:grid-cols-2 lg:items-center">
        <div>
          <p className="badge">AI operating layer for small businesses</p>
          <h1 className="mt-4 text-4xl font-bold leading-tight md:text-5xl">
            Your Business Speaks. AI Gets the Work Done.
          </h1>
          <p className="mt-4 max-w-xl text-lg text-[var(--muted)]">
            DukaanFlow turns voice notes, customer orders, stock updates, and payment messages into organized shop operations.
            Speak naturally in English, Hindi, or mixed language. Review the extracted work. Confirm before anything is saved.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/login" className="btn btn-primary">Open Raj Grocery demo</Link>
            <Link href="/register" className="btn btn-secondary">Create a shop account</Link>
          </div>
          <p className="mt-4 text-sm text-[var(--muted)]">
            Demo login: owner@rajgrocery.demo / DukaanFlow123!
          </p>
        </div>
        <div className="card p-6">
          <p className="text-sm font-semibold text-[var(--brand)]">Example shop instruction</p>
          <p className="mt-3 rounded-xl bg-[#f3efe8] p-4 text-lg">
            “Tomorrow, send 20 kilograms of rice, 10 kilograms of onions, and five boxes of cooking oil to Raj&apos;s shop.”
          </p>
          <ol className="mt-5 space-y-2 text-sm text-[var(--muted)]">
            <li>1. Understand the message</li>
            <li>2. Extract products, quantities, customer, and date</li>
            <li>3. Check stock and ask if anything is unclear</li>
            <li>4. Confirm, then update orders, inventory, and balances</li>
          </ol>
        </div>
      </section>
    </div>
  );
}
