"use client";

import { useEffect, useRef, useState } from "react";
import type { Session } from "@supabase/supabase-js";
import { toast } from "sonner";

import { ApiKeyList, NewApiKeyDialog } from "@/components/api-key-widgets";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Field, Input } from "@/components/ui/input";
import { PanelSkeleton } from "@/components/ui/skeleton";
import {
  bootstrapApiKey,
  createApiKey,
  listApiKeys,
  deleteApiKey,
  type ApiKeyRecord,
} from "@/lib/api";
import { useSupabaseSession } from "@/lib/supabase/use-session";

export function ApiKeysPanel() {
  const { session, isBooting } = useSupabaseSession();
  const [keys, setKeys] = useState<ApiKeyRecord[]>([]);
  const [newKey, setNewKey] = useState<string | null>(null);
  const [keyName, setKeyName] = useState("default");
  const [isLoading, setIsLoading] = useState(true);
  const [isMutating, setIsMutating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const didInitialLoadRef = useRef(false);

  async function refresh(currentSession: Session) {
    setError(null);
    const response = await listApiKeys(currentSession);
    setKeys(response.keys);
  }

  useEffect(() => {
    if (isBooting) return;
    if (!session) {
      setIsLoading(false);
      setError("Your session ended. Log in again to manage keys.");
      return;
    }
    if (didInitialLoadRef.current) return;
    // The session object is replaced on every auth event. The ref keeps this to
    // one load, so an effect cleanup must not cancel it: nothing would retry.
    didInitialLoadRef.current = true;

    listApiKeys(session)
      .then((response) => {
        setKeys(response.keys);
      })
      .catch((err) => {
        const message = err instanceof Error ? err.message : "Failed to load API keys";
        setError(message);
        toast.error(message);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, [isBooting, session]);

  async function mutate(action: () => Promise<{ key?: string } | unknown>) {
    if (!session) return;
    setIsMutating(true);
    setError(null);
    try {
      const response = await action();
      if (response && typeof response === "object" && "key" in response && typeof response.key === "string") {
        setNewKey(response.key);
        toast.success("API key created.");
      } else {
        toast.success("API key deleted.");
      }
      await refresh(session);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Request failed";
      setError(message);
      toast.error(message);
    } finally {
      setIsMutating(false);
    }
  }

  const activeKeys = keys.filter((key) => key.status === "active");

  if (isLoading) return <PanelSkeleton label="Loading your API keys" rows={2} />;

  return (
    <Card className="p-5 sm:p-6">
      <NewApiKeyDialog apiKey={newKey} helperText="This is the only time the full key is shown. Store it in your secrets manager." onDismiss={() => setNewKey(null)} />

      <CardHeader title="Your keys" description="They belong to your admin account." />

      <form
        className="mt-5 flex flex-col gap-3 sm:flex-row sm:items-end"
        onSubmit={(event) => {
          event.preventDefault();
          mutate(() => (activeKeys.length === 0 ? bootstrapApiKey(session!) : createApiKey(session!, keyName || "default")));
        }}
      >
        {/* The bootstrap endpoint names the first key itself. */}
        {activeKeys.length > 0 ? (
          <Field label="Key name" className="sm:w-72">
            <Input value={keyName} onChange={(event) => setKeyName(event.target.value)} placeholder="production-worker" />
          </Field>
        ) : null}
        <Button type="submit" loading={isMutating} disabled={!session}>
          {activeKeys.length === 0 ? "Create first key" : "Create key"}
        </Button>
      </form>

      {error ? (
        <Alert tone="danger" className="mt-4">
          {error}
        </Alert>
      ) : null}

      <ApiKeyList keys={keys} emptyText="You have no API keys yet." disabled={isMutating} onDelete={(key) => mutate(() => deleteApiKey(session!, key.id))} />
    </Card>
  );
}
