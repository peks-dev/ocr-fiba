"use client";

import { useState } from "react";
import { Check, Copy } from "lucide-react";
import { toast } from "sonner";

export function CodeBlock({ children, label }: { children: string; label: string }) {
  const [copied, setCopied] = useState(false);

  async function copy() {
    try {
      await navigator.clipboard.writeText(children);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      toast.error("Could not copy. Select the text and copy it manually.");
    }
  }

  return (
    <figure className="overflow-hidden rounded-card bg-inverse text-inverse-foreground">
      <figcaption className="flex items-center justify-between border-b border-inverse-foreground/15 py-1 pr-1 pl-4 text-sm text-inverse-foreground/75">
        {label}
        <button type="button" onClick={copy} className="flex h-9 items-center gap-1.5 rounded-field px-3 font-medium text-inverse-foreground hover:bg-inverse-foreground/10">
          {copied ? <Check className="size-4" aria-hidden="true" /> : <Copy className="size-4" aria-hidden="true" />}
          <span aria-live="polite">{copied ? "Copied" : "Copy"}</span>
        </button>
      </figcaption>
      <pre className="relative overflow-x-auto p-4 font-mono text-sm leading-6">
        <code>{children}</code>
      </pre>
    </figure>
  );
}
