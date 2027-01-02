"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/cn";

export type SectionTab = { href: string; label: string; step?: number; aside?: boolean };

// Route-level tabs shared by the three demos. `step` numbers an ordered flow;
// `aside` pushes a secondary destination to the far end.
export function SectionTabs({ tabs, label }: { tabs: SectionTab[]; label: string }) {
  const pathname = usePathname();
  return (
    <nav aria-label={label} className="relative -mx-4 overflow-x-auto px-4 [scrollbar-width:none] sm:mx-0 sm:px-0">
      <ul className="flex min-w-max gap-5 border-b border-border sm:gap-7">
        {tabs.map((tab) => {
          const active = pathname === tab.href || pathname.startsWith(`${tab.href}/`);
          return (
            <li key={tab.href} className={cn(tab.aside && "ml-auto")}>
              <Link
                href={tab.href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "-mb-px flex h-11 items-center gap-2 border-b-2 text-sm font-semibold whitespace-nowrap transition-colors",
                  active ? "border-primary text-ink" : "border-transparent text-muted hover:text-ink",
                )}
              >
                {tab.step ? (
                  <span
                    className={cn(
                      "font-score grid size-5 place-items-center rounded-full border text-xs leading-none",
                      active ? "border-primary bg-primary text-primary-contrast" : "border-faint",
                    )}
                  >
                    {tab.step}
                  </span>
                ) : null}
                {tab.label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
