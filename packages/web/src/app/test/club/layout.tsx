import type { Metadata } from "next";

import { DemoHeader } from "@/components/demo-header";
import { requireDemoAccess } from "@/lib/auth/account";

export const metadata: Metadata = {
  title: "Club analysis",
  description: "Track roster performance from FIBA scoresheets and discover player trends over time.",
};

const tabs = [
  { href: "/test/club/overview", label: "Overview" },
  { href: "/test/club/players", label: "Players" },
  { href: "/test/club/roster", label: "Roster" },
  { href: "/test/club/capture", label: "Capture" },
];

export default async function ClubDemoLayout({ children }: { children: React.ReactNode }) {
  await requireDemoAccess("club");

  return (
    <div className="space-y-5 sm:space-y-7">
      <DemoHeader title="Club analysis" description="Import game sheets, build the roster from the names on them, and see who is improving." tabs={tabs} tabsLabel="Club analysis sections" />
      {children}
    </div>
  );
}
