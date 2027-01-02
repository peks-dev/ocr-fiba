import type { Metadata } from "next";
import { Suspense } from "react";

import { AuthCard } from "@/components/auth-card";
import { AuthFrame } from "@/components/auth-frame";
import { RunningScoreArt } from "@/components/running-score";

export const metadata: Metadata = { title: "Log in" };

export default function LoginPage() {
  return (
    <div className="grid min-h-dvh lg:grid-cols-[minmax(24rem,5fr)_7fr]">
      <AuthFrame>
        <Suspense>
          <AuthCard />
        </Suspense>
      </AuthFrame>

      <aside className="hidden flex-col justify-center gap-10 border-l border-border px-10 py-10 lg:flex xl:px-20">
        <p className="max-w-xl text-4xl leading-[1.1] font-semibold tracking-tight text-balance text-ink xl:text-5xl">Turn FIBA scoresheets into structured data.</p>
        <RunningScoreArt />
      </aside>
    </div>
  );
}
