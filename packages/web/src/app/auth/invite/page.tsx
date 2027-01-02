import type { Metadata } from "next";

import { AuthFrame } from "@/components/auth-frame";
import { InviteSetupCard } from "@/components/invite-setup-card";

export const metadata: Metadata = { title: "Accept invitation" };

export default function InvitePage() {
  return (
    <AuthFrame>
      <InviteSetupCard />
    </AuthFrame>
  );
}
