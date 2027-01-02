"use client";

import { useSyncExternalStore } from "react";

const subscribe = () => () => {};

// The server does not know the reader's time zone, so it renders the UTC date
// and the browser swaps in the local date and time after hydration.
export function LocalTime({ value, className }: { value: string; className?: string }) {
  const isClient = useSyncExternalStore(subscribe, () => true, () => false);
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return <span className={className}>—</span>;
  const text = isClient
    ? date.toLocaleString("en", { dateStyle: "medium", timeStyle: "short" })
    : date.toLocaleDateString("en", { dateStyle: "medium", timeZone: "UTC" });
  return (
    <time dateTime={value} className={className}>
      {text}
    </time>
  );
}
