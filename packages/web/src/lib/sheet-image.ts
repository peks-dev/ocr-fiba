// Keeps the photo of the current run available while the referee moves from
// capture to reconcile, so corrections can be checked against the paper. It
// lives in memory only: a full page reload drops it and the viewer hides.
let current: { runId: string; url: string } | null = null;

export function rememberSheetImage(runId: string, file: File): void {
  if (current) URL.revokeObjectURL(current.url);
  current = { runId, url: URL.createObjectURL(file) };
}

export function recallSheetImage(runId: string): string | null {
  return current?.runId === runId ? current.url : null;
}
