"use client";

import { AlertDialog } from "radix-ui";

import { buttonVariants } from "./button";

export function ConfirmDialog({
  trigger,
  title,
  description,
  confirmLabel,
  cancelLabel = "Cancel",
  onConfirm,
}: {
  trigger: React.ReactNode;
  title: string;
  description: React.ReactNode;
  confirmLabel: string;
  cancelLabel?: string;
  onConfirm: () => void;
}) {
  return (
    <AlertDialog.Root>
      <AlertDialog.Trigger asChild>{trigger}</AlertDialog.Trigger>
      <AlertDialog.Portal>
        <AlertDialog.Overlay className="fixed inset-0 z-50 bg-black/50 data-[state=open]:animate-fade" />
        <div className="pointer-events-none fixed inset-0 z-50 grid items-end p-4 sm:place-items-center">
          <AlertDialog.Content className="pointer-events-auto w-full max-w-md rounded-panel border border-border bg-surface p-5 shadow-xl data-[state=open]:animate-pop sm:p-6">
            <AlertDialog.Title className="text-lg font-semibold tracking-tight text-ink">{title}</AlertDialog.Title>
            <AlertDialog.Description className="mt-2 text-sm leading-6 text-muted">{description}</AlertDialog.Description>
            <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
              <AlertDialog.Cancel className={buttonVariants({ variant: "secondary" })}>{cancelLabel}</AlertDialog.Cancel>
              <AlertDialog.Action className={buttonVariants({ variant: "danger" })} onClick={onConfirm}>
                {confirmLabel}
              </AlertDialog.Action>
            </div>
          </AlertDialog.Content>
        </div>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}
