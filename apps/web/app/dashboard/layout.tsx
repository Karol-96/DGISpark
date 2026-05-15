import Link from "next/link";

export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const DEMO = !process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;
  const UserSlot = DEMO
    ? () => <div className="text-xs text-black/40">demo user</div>
    : (await import("@clerk/nextjs")).UserButton;
  return (
    <div className="min-h-screen flex">
      <aside className="w-60 border-r border-black/10 bg-white/50 p-6">
        <Link href="/dashboard" className="font-display text-xl">ContentFactory</Link>
        <nav className="mt-10 space-y-1 text-sm">
          {[
            ["Home", "/dashboard"],
            ["Calendar", "/dashboard/calendar"],
            ["Content Library", "/dashboard/library"],
            ["Requests", "/dashboard/requests"],
            ["Approvals", "/dashboard/approvals"],
            ["Settings", "/dashboard/settings"],
          ].map(([label, href]) => (
            <Link key={href} href={href} className="block px-3 py-2 rounded-lg hover:bg-black/5">{label}</Link>
          ))}
        </nav>
      </aside>
      <main className="flex-1 p-10">
        <div className="flex justify-end mb-6"><UserSlot {...(DEMO ? {} : { afterSignOutUrl: "/" } as any)} /></div>
        {children}
      </main>
    </div>
  );
}
