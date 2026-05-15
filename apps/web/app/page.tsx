import Link from "next/link";

const tiers = [
  { code: "starter", name: "Starter", price: 399, items: ["8 reels / month", "AI captions & hooks", "Instagram + Facebook publishing"] },
  { code: "growth", name: "Growth", price: 799, items: ["16 reels / month", "4 banner ads", "Performance dashboard", "Priority editor SLA"], featured: true },
  { code: "pro", name: "Pro", price: 1499, items: ["24 reels / month", "8 banner ads", "1 monthly on-location shoot", "Dedicated strategist"], soon: true },
];

export default function Landing() {
  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <nav className="flex items-center justify-between mb-24">
        <div className="text-xl font-display">ContentFactory</div>
        <div className="flex gap-3">
          <Link href="/sign-in" className="btn-ghost">Sign in</Link>
          <Link href="/sign-up" className="btn-primary">Start free</Link>
        </div>
      </nav>

      <section className="grid md:grid-cols-2 gap-12 items-center">
        <div>
          <h1 className="font-display text-5xl md:text-6xl leading-[1.05] tracking-tight">
            Done-for-you social content.<br />
            <span className="text-accent">Built for Australian businesses.</span>
          </h1>
          <p className="mt-6 text-lg text-black/70 max-w-lg">
            Upload your raw footage or book a local shoot. We handle the edit, brand-true captions, scheduling, and publishing across Instagram and Facebook.
          </p>
          <div className="mt-8 flex gap-3">
            <Link href="/sign-up" className="btn-accent">Get my AI brand profile</Link>
            <Link href="#pricing" className="btn-ghost">See plans</Link>
          </div>
          <p className="mt-4 text-sm text-black/50">60-second brand audit • No credit card</p>
        </div>
        <div className="card aspect-square flex items-center justify-center">
          <div className="text-center text-black/40">
            <div className="font-display text-2xl">Magic moment</div>
            <div className="text-sm mt-2">AI brand profile preview</div>
          </div>
        </div>
      </section>

      <section id="pricing" className="mt-32">
        <h2 className="font-display text-3xl mb-8">Plans</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {tiers.map((t) => (
            <div key={t.code} className={`card ${t.featured ? "ring-2 ring-accent" : ""}`}>
              <div className="flex items-baseline justify-between">
                <div className="font-display text-2xl">{t.name}</div>
                {t.soon && <span className="chip text-xs">Soon</span>}
              </div>
              <div className="mt-2 text-3xl font-display">
                ${t.price}
                <span className="text-base text-black/50"> / mo</span>
              </div>
              <ul className="mt-6 space-y-2 text-sm">
                {t.items.map((i) => <li key={i}>· {i}</li>)}
              </ul>
              {!t.soon && (
                <Link href="/sign-up" className={`mt-6 w-full inline-block text-center ${t.featured ? "btn-accent" : "btn-primary"}`}>
                  Choose {t.name}
                </Link>
              )}
            </div>
          ))}
        </div>
      </section>

      <footer className="mt-32 pt-8 border-t border-black/10 text-sm text-black/50 flex justify-between">
        <div>© ContentFactory</div>
        <div className="flex gap-6">
          <Link href="/legal/terms">Terms</Link>
          <Link href="/legal/privacy">Privacy</Link>
        </div>
      </footer>
    </main>
  );
}
