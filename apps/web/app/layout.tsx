import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "ContentFactory — done-for-you social content",
  description: "AI-assisted brand profiling, editing, scheduling, and publishing for Australian businesses.",
};

const DEMO = !process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  if (DEMO) {
    return (
      <html lang="en">
        <body className="min-h-screen antialiased">
          <div className="fixed top-3 right-3 z-50 text-[11px] bg-accent text-white px-2 py-1 rounded-full shadow">demo mode</div>
          {children}
        </body>
      </html>
    );
  }
  // Lazy require so build doesn't fail without Clerk keys
  const { ClerkProvider } = await import("@clerk/nextjs");
  const { Providers } = await import("@/components/providers");
  return (
    <ClerkProvider>
      <html lang="en">
        <body className="min-h-screen antialiased">
          <Providers>{children}</Providers>
        </body>
      </html>
    </ClerkProvider>
  );
}
