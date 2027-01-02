import { Nav } from "@/components/nav";
import type { CurrentUserAccount } from "@/lib/auth/account";

export function AppShell({ current, children }: { current: CurrentUserAccount; children: React.ReactNode }) {
  const { user, account } = current;
  return (
    <div className="min-h-dvh">
      <Nav email={user.email} role={account.role} assignedDemo={account.assigned_demo} />
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-10">{children}</main>
    </div>
  );
}
