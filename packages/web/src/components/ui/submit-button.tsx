"use client";

import { useFormStatus } from "react-dom";

import { Button, type ButtonProps } from "./button";

// Submit button for server-action forms: shows progress and blocks double sends.
export function SubmitButton({ pendingLabel, children, ...props }: ButtonProps & { pendingLabel: string }) {
  const { pending } = useFormStatus();
  return (
    <Button type="submit" loading={pending} {...props}>
      {pending ? pendingLabel : children}
    </Button>
  );
}
