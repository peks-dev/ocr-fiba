// The mark is one cell of the running-score column: a made basket, struck through.
export function BrandMark({ className = "size-8" }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true">
      <rect x="1" y="1" width="30" height="30" rx="5" className="fill-surface stroke-ink" strokeWidth="2" />
      <path d="M11 1v30" className="stroke-ink" strokeWidth="1.5" />
      <path d="M14 25 27 7" className="stroke-pen-odd" strokeWidth="3" strokeLinecap="round" />
      <circle cx="6.2" cy="16" r="2.4" className="fill-pen-even" />
    </svg>
  );
}

export function Brand() {
  return (
    <span className="flex items-center gap-2.5 text-base font-semibold tracking-tight text-ink">
      <BrandMark />
      FIBA OCR
    </span>
  );
}
