"use client";

import { useTheme } from "next-themes";
import { Toaster } from "sonner";

export function AppToaster() {
  const { theme } = useTheme();
  return <Toaster richColors closeButton position="top-center" theme={(theme as "light" | "dark" | "system") ?? "system"} />;
}
