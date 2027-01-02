"use client";

import { useEffect, useMemo, useState, type FormEvent } from "react";
import Link from "next/link";
import type { EmailOtpType } from "@supabase/supabase-js";
import { toast } from "sonner";

import { AuthHeading } from "@/components/auth-frame";
import { Alert } from "@/components/ui/alert";
import { Button, buttonVariants } from "@/components/ui/button";
import { Field, PasswordInput } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { createClient } from "@/lib/supabase/client";

type AssignedDemo = "referee" | "player" | "club";
type AccountRole = "admin" | "tester";

type AccountPayload = {
  email: string;
  role: AccountRole;
  status?: string;
  assigned_demo: AssignedDemo | null;
  accepted_at: string | null;
};

type InviteStatus = "checking" | "ready" | "error" | "complete";

const demoLabels: Record<AssignedDemo, string> = {
  player: "Player tracker",
  referee: "Cierre de acta",
  club: "Club analysis",
};

const demoHomePaths: Record<AssignedDemo, string> = {
  player: "/test/player",
  referee: "/test/referee",
  club: "/test/club",
};

export function InviteSetupCard() {
  const [status, setStatus] = useState<InviteStatus>("checking");
  const [error, setError] = useState<string | null>(null);
  const [account, setAccount] = useState<AccountPayload | null>(null);
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const destination = useMemo(() => destinationForAccount(account), [account]);

  useEffect(() => {
    let isMounted = true;

    async function prepareInviteSession() {
      const supabase = createClient();
      const url = new URL(window.location.href);
      const hashParams = new URLSearchParams(url.hash.replace(/^#/, ""));
      const accessToken = hashParams.get("access_token");
      const refreshToken = hashParams.get("refresh_token");
      const code = url.searchParams.get("code");
      const tokenHash = url.searchParams.get("token_hash");
      const type = url.searchParams.get("type") as EmailOtpType | null;
      const hasAuthParams = Boolean((accessToken && refreshToken) || code || (tokenHash && type));

      try {
        if (accessToken && refreshToken) {
          const { error: sessionError } = await supabase.auth.setSession({ access_token: accessToken, refresh_token: refreshToken });
          if (sessionError) throw sessionError;
          clearAuthParamsFromUrl(url.pathname);
        } else if (code) {
          const { error: codeError } = await supabase.auth.exchangeCodeForSession(code);
          if (codeError) throw codeError;
          clearAuthParamsFromUrl(url.pathname);
        } else if (tokenHash && type) {
          const { error: otpError } = await supabase.auth.verifyOtp({ token_hash: tokenHash, type });
          if (otpError) throw otpError;
          clearAuthParamsFromUrl(url.pathname);
        }

        const {
          data: { user },
          error: userError,
        } = await supabase.auth.getUser();

        if (userError) throw userError;
        if (!user) {
          throw new Error("This invite link is missing or expired. Ask the admin to send a new invitation.");
        }

        const { data: accountData, error: accountError } = await supabase
          .from("accounts")
          .select("email,role,status,assigned_demo,accepted_at")
          .eq("supabase_user_id", user.id)
          .single();

        if (accountError || !accountData) {
          throw new Error("Your product account is not ready yet. Ask the admin to verify your invite.");
        }

        const nextAccount = accountData as AccountPayload;
        if (nextAccount.status && nextAccount.status !== "active") {
          throw new Error("This account is inactive. Contact an administrator.");
        }
        if (!hasAuthParams && nextAccount.accepted_at) {
          window.location.assign(destinationForAccount(nextAccount));
          return;
        }

        if (!isMounted) return;
        setAccount(nextAccount);
        setStatus("ready");
      } catch (cause) {
        if (!isMounted) return;
        const message = cause instanceof Error ? cause.message : "Could not verify the invitation link.";
        setError(message);
        setStatus("error");
      }
    }

    void prepareInviteSession();
    return () => {
      isMounted = false;
    };
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    if (password.length < 6) {
      setError("Password must be at least 6 characters.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setIsSubmitting(true);
    const supabase = createClient();
    const { error: updateError } = await supabase.auth.updateUser({ password });

    if (updateError) {
      const message = updateError.message || "Could not set your password.";
      setError(message);
      setIsSubmitting(false);
      return;
    }

    let nextDestination = destination;
    try {
      const response = await fetch("/auth/accept-invite", { method: "POST" });
      const payload = (await response.json()) as { destination?: string };
      if (response.ok && payload.destination) nextDestination = payload.destination;
    } catch {
      // Password update succeeded; use the client-side account destination as a safe fallback.
    }

    setStatus("complete");
    toast.success("Password set successfully.");
    window.location.assign(nextDestination || "/login");
  }

  return (
    <div>
      <AuthHeading title="Set your password" description="Choose a password to accept the invitation. You will go straight to your demo." />

      {status === "checking" ? (
        <div role="status" className="space-y-5">
          <span className="sr-only">Checking your invitation link</span>
          <Skeleton className="h-12" />
          <Skeleton className="h-16" />
          <Skeleton className="h-16" />
        </div>
      ) : null}

      {status === "error" ? (
        <div className="space-y-4">
          <Alert tone="danger">{error || "Could not verify the invitation link."}</Alert>
          <Link className={buttonVariants({ variant: "secondary", size: "lg", className: "w-full" })} href="/login">
            Back to log in
          </Link>
        </div>
      ) : null}

      {status === "ready" || status === "complete" ? (
        <form className="space-y-5" onSubmit={handleSubmit}>
          {account ? (
            <dl className="divide-y divide-border rounded-card border border-border text-sm">
              <div className="flex justify-between gap-4 px-3.5 py-2.5">
                <dt className="text-muted">Account</dt>
                <dd className="truncate font-semibold text-ink">{account.email}</dd>
              </div>
              {account.role === "tester" && account.assigned_demo ? (
                <div className="flex justify-between gap-4 px-3.5 py-2.5">
                  <dt className="text-muted">Demo</dt>
                  <dd className="font-semibold text-ink">{demoLabels[account.assigned_demo]}</dd>
                </div>
              ) : null}
            </dl>
          ) : null}

          <Field label="Password" hint="At least 6 characters.">
            <PasswordInput autoComplete="new-password" minLength={6} value={password} onChange={(event) => setPassword(event.target.value)} required />
          </Field>
          <Field label="Repeat password">
            <PasswordInput autoComplete="new-password" minLength={6} value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} required />
          </Field>

          {error ? <Alert tone="danger">{error}</Alert> : null}

          <Button type="submit" size="lg" className="w-full" loading={isSubmitting} disabled={status === "complete"}>
            {isSubmitting ? "Setting password" : "Set password and continue"}
          </Button>
        </form>
      ) : null}
    </div>
  );
}

function destinationForAccount(account: AccountPayload | null) {
  if (!account) return "/login";
  if (account.role === "admin") return "/admin";
  if (account.assigned_demo) return demoHomePaths[account.assigned_demo];
  return "/login";
}

function clearAuthParamsFromUrl(pathname: string) {
  window.history.replaceState({}, document.title, pathname);
}
