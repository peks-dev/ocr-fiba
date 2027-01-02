import type { Metadata } from "next";

import { DemoHeader } from "@/components/demo-header";
import { requireDemoAccess } from "@/lib/auth/account";

export const metadata: Metadata = {
  title: "Player tracker",
  description: "Capture games from FIBA scoresheets and track your personal progress over time.",
};

const tabs = [
  { href: "/test/player/capture", label: "Capture" },
  { href: "/test/player/progress", label: "Progress" },
  { href: "/test/player/history", label: "History" },
];

export default async function SinglePlayerDemoLayout({ children }: { children: React.ReactNode }) {
  await requireDemoAccess("player");

  return (
    <div className="space-y-5 sm:space-y-7">
      <DemoHeader title="Player tracker" description="Photograph the scoresheet, pick your name, and follow your averages over the season." tabs={tabs} tabsLabel="Player tracker sections" />
      {children}
    </div>
  );
}
