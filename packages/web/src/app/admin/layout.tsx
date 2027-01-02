import { AppShell } from "@/components/app-shell";
import { requireAdminAccount } from "@/lib/auth/account";

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const current = await requireAdminAccount();
  return <AppShell current={current}>{children}</AppShell>;
}
