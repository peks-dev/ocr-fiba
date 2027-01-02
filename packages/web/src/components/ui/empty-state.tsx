import Link from "next/link";
import type { LucideIcon } from "lucide-react";

import { buttonVariants } from "./button";

export function EmptyState({
  icon: Icon,
  title,
  description,
  ctaHref,
  ctaLabel,
}: {
  icon?: LucideIcon;
  title: string;
  description: string;
  ctaHref?: string;
  ctaLabel?: string;
}) {
  return (
    <div className="flex flex-col items-center rounded-card border border-dashed border-faint/60 px-5 py-10 text-center sm:py-14">
      {Icon ? <Icon className="mb-4 size-7 text-faint" strokeWidth={1.5} aria-hidden="true" /> : null}
      <p className="text-base font-semibold text-ink">{title}</p>
      <p className="mt-1.5 max-w-md text-sm leading-6 text-pretty text-muted">{description}</p>
      {ctaHref?.startsWith("/") && ctaLabel ? (
        <Link href={ctaHref} className={buttonVariants({ className: "mt-5" })}>
          {ctaLabel}
        </Link>
      ) : null}
    </div>
  );
}
