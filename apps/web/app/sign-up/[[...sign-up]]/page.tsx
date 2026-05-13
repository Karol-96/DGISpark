import Link from "next/link";

export default async function Page() {
  if (!process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY) {
    return (
      <main className="min-h-screen flex flex-col items-center justify-center gap-4 px-6">
        <h1 className="font-display text-3xl">Sign up</h1>
        <p className="text-black/60 text-sm">Auth disabled in demo mode — jumping you to onboarding.</p>
        <Link href="/onboarding" className="btn-accent">Start onboarding →</Link>
      </main>
    );
  }
  const { SignUp } = await import("@clerk/nextjs");
  return <div className="min-h-screen flex items-center justify-center"><SignUp afterSignUpUrl="/onboarding" /></div>;
}
