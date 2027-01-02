"use client";

import { useEffect, useRef, useState } from "react";
import type { Session } from "@supabase/supabase-js";
import { toast } from "sonner";

import { ApiKeyList, NewApiKeyDialog } from "@/components/api-key-widgets";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Field, Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { PanelSkeleton } from "@/components/ui/skeleton";
import {
  createAccountApiKey,
  deleteAccountApiKey,
  listAccountApiKeys,
  listAdminAccounts,
  type AccountRecord,
  type ApiKeyRecord,
} from "@/lib/api";
import { useSupabaseSession } from "@/lib/supabase/use-session";

export function AccountKeysPanel() {
  const { session, isBooting } = useSupabaseSession();
  const [accounts, setAccounts] = useState<AccountRecord[]>([]);
  const [selectedAccountId, setSelectedAccountId] = useState<string>("");
  const [keys, setKeys] = useState<ApiKeyRecord[]>([]);
  const [newKey, setNewKey] = useState<string | null>(null);
  const [keyName, setKeyName] = useState("default");
  const [isLoading, setIsLoading] = useState(true);
  const [isMutating, setIsMutating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const didInitialLoadRef = useRef(false);

  const selectedAccount = accounts.find((account) => account.id === selectedAccountId) ?? null;

  async function loadKeys(currentSession: Session, accountId: string) {
    const response = await listAccountApiKeys(currentSession, accountId);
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

    async function load() {
      try {
        const response = await listAdminAccounts(session!);
        const nextAccounts = response.accounts;
        setAccounts(nextAccounts);
        const initialId = nextAccounts[0]?.id ?? "";
        setSelectedAccountId(initialId);
        if (initialId) {
          const keysResponse = await listAccountApiKeys(session!, initialId);
          setKeys(keysResponse.keys);
        }
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to load accounts";
        setError(message);
        toast.error(message);
      } finally {
        setIsLoading(false);
      }
    }

    void load();
  }, [isBooting, session]);

  async function onSelectAccount(accountId: string) {
    if (!session) return;
    setSelectedAccountId(accountId);
    setNewKey(null);
    setError(null);
    setIsMutating(true);
    try {
      await loadKeys(session, accountId);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load API keys";
      setError(message);
      toast.error(message);
      setKeys([]);
    } finally {
      setIsMutating(false);
    }
  }

  async function issueKey() {
    if (!session || !selectedAccountId) return;
    setIsMutating(true);
    setError(null);
    try {
      const response = await createAccountApiKey(session, selectedAccountId, keyName || "default");
      setNewKey(response.key);
      toast.success("API key created.");
      await loadKeys(session, selectedAccountId);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Request failed";
      setError(message);
      toast.error(message);
    } finally {
      setIsMutating(false);
    }
  }

  async function revokeKey(key: ApiKeyRecord) {
    if (!session || !selectedAccountId) return;
    setIsMutating(true);
    setError(null);
    try {
      await deleteAccountApiKey(session, selectedAccountId, key.id);
      toast.success("API key deleted.");
      await loadKeys(session, selectedAccountId);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Request failed";
      setError(message);
      toast.error(message);
    } finally {
      setIsMutating(false);
    }
  }

  if (isLoading) return <PanelSkeleton label="Loading accounts" rows={2} />;

  const canIssue = selectedAccount?.status === "active";

  return (
    <Card className="p-5 sm:p-6">
      <NewApiKeyDialog
        apiKey={newKey}
        helperText={`This is the only time the full key is shown. Send it to ${selectedAccount?.email || "the account owner"} through a private channel.`}
        onDismiss={() => setNewKey(null)}
      />

      <CardHeader title="Keys for other accounts" description="Pick an account to see its keys or issue a new one." />

      <form
        className="mt-5 grid gap-3 sm:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)_auto] sm:items-end"
        onSubmit={(event) => {
          event.preventDefault();
          void issueKey();
        }}
      >
        <div className="min-w-0">
          <label htmlFor="key-account" className="mb-1.5 block text-sm font-medium text-ink">
            Account
          </label>
          <Select
            id="key-account"
            value={selectedAccountId}
            onValueChange={onSelectAccount}
            disabled={isMutating || accounts.length === 0}
            placeholder="No accounts found"
            options={accounts.map((account) => ({
              value: account.id,
              label: account.email || account.id,
              hint: account.status === "active" ? account.role : account.status,
            }))}
          />
        </div>
        <Field label="Key name">
          <Input value={keyName} onChange={(event) => setKeyName(event.target.value)} placeholder="production-worker" disabled={!canIssue} />
        </Field>
        <Button type="submit" loading={isMutating} disabled={!canIssue}>
          Issue key
        </Button>
      </form>

      {selectedAccount && !canIssue ? (
        <Alert className="mt-4">This account is {selectedAccount.status}. Keys can only be issued to active accounts.</Alert>
      ) : null}
      {error ? (
        <Alert tone="danger" className="mt-4">
          {error}
        </Alert>
      ) : null}

      <ApiKeyList
        keys={keys}
        emptyText={selectedAccount ? "This account has no API keys yet." : "Select an account to see its keys."}
        disabled={isMutating}
        onDelete={revokeKey}
      />
    </Card>
  );
}
