"use client";

import { useState, type FormEvent } from "react";
import { useSearchParams } from "next/navigation";
import { AuthHeading } from "@/components/auth-frame";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field, Input, PasswordInput } from "@/components/ui/input";

export function AuthCard() {
  const searchParams = useSearchParams();
  const requestedNextPath = getSafeNextPath(searchParams.get("next"));
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const initialError = searchParams.get("error");
  const [error, setError] = useState<string | null>(initialError);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const response = await fetch("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, next: requestedNextPath }),
      });
      const payload = (await response.json()) as { destination?: string; error?: string };

      if (!response.ok || !payload.destination) {
        const message = payload.error || "Could not log in.";
        setError(message);
        setIsLoading(false);
        return;
      }

      window.location.assign(payload.destination);
    } catch {
      const message = "Could not reach the login service. Please try again.";
      setError(message);
      setIsLoading(false);
    }
  }

  return (
    <div>
      <AuthHeading title="Log in" description="Access is by invitation. If you don't have an account, ask your administrator for a link." />

      <form className="space-y-5" onSubmit={handleSubmit}>
        <Field label="Email">
          <Input
            name="email"
            type="email"
            autoComplete="username"
            placeholder="you@example.com"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />
        </Field>
        <Field label="Password">
          <PasswordInput name="password" autoComplete="current-password" minLength={6} value={password} onChange={(event) => setPassword(event.target.value)} required />
        </Field>

        {error ? (
          <Alert tone="danger">
            {error.includes("Email not confirmed") ? "Your email is not confirmed yet. Open the invitation email, set your password, then log in." : error}
          </Alert>
        ) : null}

        <Button type="submit" size="lg" loading={isLoading} className="w-full">
          {isLoading ? "Logging in" : "Log in"}
        </Button>
      </form>
    </div>
  );
}

function getSafeNextPath(value: string | null) {
  if (!value || !value.startsWith("/") || value.startsWith("//")) return null;
  return value;
}
