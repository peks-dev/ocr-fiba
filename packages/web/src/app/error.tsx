"use client";

import { useEffect } from "react";

import { AuthFrame, AuthHeading } from "@/components/auth-frame";
import { Button } from "@/components/ui/button";

export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <AuthFrame>
      <AuthHeading title="This page could not load" description="Games and corrections saved in this browser are not affected. Try again in a few seconds." />
      <Button size="lg" onClick={reset}>
        Try again
      </Button>
      {error.digest ? <p className="mt-4 font-mono text-xs text-muted">Reference: {error.digest}</p> : null}
    </AuthFrame>
  );
}
