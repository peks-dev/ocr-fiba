import { AppShell } from "@/components/app-shell";
import { requireCurrentUserAccount } from "@/lib/auth/account";

export default async function DocsLayout({ children }: { children: React.ReactNode }) {
  const current = await requireCurrentUserAccount();
  return <AppShell current={current}>{children}</AppShell>;
}
