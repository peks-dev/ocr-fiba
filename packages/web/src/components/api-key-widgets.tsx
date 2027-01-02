"use client";

import { KeyRound } from "lucide-react";
import { Dialog } from "radix-ui";

import { CodeBlock } from "@/components/code-block";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { LocalTime } from "@/components/ui/local-time";
import type { ApiKeyRecord } from "@/lib/api";

// The raw key exists only here, in memory. It stays on screen until the person
// says they saved it, so a stray click outside cannot lose it.
export function NewApiKeyDialog({ apiKey, helperText, onDismiss }: { apiKey: string | null; helperText: string; onDismiss: () => void }) {
  return (
    <Dialog.Root open={apiKey !== null}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-50 bg-black/50 data-[state=open]:animate-fade" />
        <div className="pointer-events-none fixed inset-0 z-50 grid items-end p-4 sm:place-items-center">
          <Dialog.Content
            onEscapeKeyDown={(event) => event.preventDefault()}
            onPointerDownOutside={(event) => event.preventDefault()}
            className="pointer-events-auto w-full max-w-lg min-w-0 rounded-panel border border-border bg-surface p-5 shadow-xl data-[state=open]:animate-pop sm:p-6"
          >
            <Dialog.Title className="text-lg font-semibold tracking-tight text-ink">Save this key now</Dialog.Title>
            <Dialog.Description className="mt-2 mb-5 text-sm leading-6 text-muted">{helperText}</Dialog.Description>
            {apiKey ? <CodeBlock label="API key">{apiKey}</CodeBlock> : null}
            <Button className="mt-5 w-full" onClick={onDismiss}>
              I saved the key
            </Button>
          </Dialog.Content>
        </div>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export function ApiKeyList({ keys, emptyText, disabled, onDelete }: { keys: ApiKeyRecord[]; emptyText: string; disabled: boolean; onDelete: (key: ApiKeyRecord) => void }) {
  if (keys.length === 0) {
    return <p className="mt-5 rounded-card border border-dashed border-faint/60 px-5 py-8 text-center text-sm text-muted">{emptyText}</p>;
  }
  return (
    <ul className="mt-5 divide-y divide-border border-t border-border">
      {keys.map((key) => (
        <li key={key.id} className="flex items-center gap-4 py-3 last:pb-0">
          <KeyRound className="hidden size-4.5 shrink-0 text-faint sm:block" aria-hidden="true" />
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <p className="truncate text-sm font-semibold text-ink">{key.name}</p>
              <Badge tone={key.status === "active" ? "success" : "neutral"} className="capitalize">
                {key.status}
              </Badge>
            </div>
            <p className="mt-0.5 truncate text-sm text-muted">
              <code className="font-mono text-xs">{key.key_prefix}…</code> created <LocalTime value={key.created_at} />
            </p>
          </div>
          <ConfirmDialog
            trigger={
              <Button variant="danger-ghost" size="sm" disabled={disabled} aria-label={`Delete key ${key.name}`}>
                Delete
              </Button>
            }
            title={`Delete “${key.name}”?`}
            description="Programs that use this key stop working right away. This can't be undone."
            confirmLabel="Delete key"
            onConfirm={() => onDelete(key)}
          />
        </li>
      ))}
    </ul>
  );
}
