import { clsx, type ClassValue } from "clsx";
import { extendTailwindMerge } from "tailwind-merge";

// Teach tailwind-merge the custom radius tokens from globals.css so a caller's
// `rounded-*` override wins over a component default.
const twMerge = extendTailwindMerge({
  extend: { theme: { radius: ["panel", "card", "field"] } },
});

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
