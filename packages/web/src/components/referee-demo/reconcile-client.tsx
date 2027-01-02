"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ArrowRight, Check, ChevronDown, FileCheck, Image as ImageIcon } from "lucide-react";
import { toast } from "sonner";

import { Badge, type BadgeTone } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/cn";
import { recallSheetImage } from "@/lib/sheet-image";

import { readDraft, writeDraft } from "./draft";
import { applySuggestion } from "./reconcile-utils";
import { computeReconciliation, finalScore, teamName } from "./validation";
import { buildSheetSections, firstActionableSection, nextSectionId, type SheetSectionId } from "./sections";
import { ReconcileSectionEditor } from "./reconcile-sections";
import { DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel } from "./plugins";
import { SheetViewer } from "./sheet-viewer";
import type { ConfidenceSectionKey, OcrResult, Suggestion } from "./types";
import { Scoreboard, StatusLine } from "./ui";

const DEFAULT_BASE_PATH = "/test/referee";

export function ReconcileClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [runId, setRunId] = useState<string | null>(null);
  const [result, setResult] = useState<OcrResult | null>(null);
  const [activeSectionId, setActiveSectionId] = useState<SheetSectionId | null>(null);
  const [validationPlugins, setValidationPlugins] = useState<string[]>(DEFAULT_REFEREE_PLUGIN_IDS);
  const [isBooting, setIsBooting] = useState(true);
  const [sheetUrl, setSheetUrl] = useState<string | null>(null);
  const [isSheetOpen, setIsSheetOpen] = useState(false);
  const resultRef = useRef<OcrResult | null>(null);
  const editorRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    const draft = readDraft();
    if (draft) {
      setRunId(draft.runId);
      setSheetUrl(recallSheetImage(draft.runId));
      setResult(draft.result);
      resultRef.current = draft.result;
      setValidationPlugins(draft.validationPlugins?.length ? draft.validationPlugins : pluginsFromWarnings(draft.result));
    }
    setIsBooting(false);
  }, []);

  const summary = useMemo(() => (result ? computeReconciliation(result) : null), [result]);
  const sections = useMemo(() => (result && summary ? buildSheetSections(result, summary.issues) : []), [result, summary]);

  useEffect(() => {
    if (!result || !summary || activeSectionId) return;
    setActiveSectionId(firstActionableSection(buildSheetSections(result, summary.issues)));
  }, [activeSectionId, result, summary]);

  function update(change: OcrResult | ((current: OcrResult) => OcrResult)) {
    const next = typeof change === "function" ? change(resultRef.current!) : change;
    resultRef.current = next;
    setResult(next);
    if (runId) writeDraft(runId, next, validationPlugins);
  }

  function onApply(suggestion: Suggestion) {
    if (!result) return;
    update(applySuggestion(result, suggestion));
    toast.success("Sugerencia aplicada.");
  }

  function goToSection(id: SheetSectionId) {
    setActiveSectionId(id);
    requestAnimationFrame(() => {
      const editor = editorRef.current;
      if (!editor) return;
      // Long sections leave the page scrolled past the start of the next one.
      if (editor.getBoundingClientRect().top < 56) editor.scrollIntoView({ block: "start" });
      editor.focus({ preventScroll: true });
    });
  }

  if (isBooting) return <PanelSkeleton label="Cargando el acta" />;

  if (!result || !runId || !summary || !activeSectionId) {
    return (
      <EmptyState
        icon={FileCheck}
        title="No hay un acta en curso"
        description="Captura un acta y aquí verás solo lo que hay que corregir."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capturar un acta"
      />
    );
  }

  const activeSection = sections.find((section) => section.id === activeSectionId) || sections[0];
  const nextId = nextSectionId(sections, activeSection.id);

  return (
    <div className="space-y-5 pb-24 sm:pb-0">
      <Card className="px-4 py-5 sm:p-6">
        <Scoreboard
          teamA={teamName(result, "team_a")}
          teamB={teamName(result, "team_b")}
          scoreA={finalScore(result, "team_a")}
          scoreB={finalScore(result, "team_b")}
        />
        <div className="mt-4 flex flex-wrap items-center justify-center gap-x-5 gap-y-2 border-t border-border pt-4 sm:mt-5">
          <StatusLine status={summary.status} blockingCount={summary.blockingCount} />
          {sheetUrl ? (
            <Button variant="secondary" size="sm" aria-pressed={isSheetOpen} onClick={() => setIsSheetOpen((open) => !open)}>
              <ImageIcon aria-hidden="true" />
              {isSheetOpen ? "Ocultar foto" : "Ver foto del acta"}
            </Button>
          ) : null}
        </div>
      </Card>

      <div className="grid gap-5 lg:grid-cols-[15rem_minmax(0,1fr)] lg:items-start lg:gap-6">
        <nav aria-label="Secciones del acta" className="relative -mx-4 overflow-x-auto px-4 [scrollbar-width:none] sm:mx-0 sm:px-0 lg:sticky lg:top-20">
          <ul className="flex min-w-max gap-2 py-0.5 lg:min-w-0 lg:flex-col lg:gap-0.5">
            {sections.map((section) => {
              const active = section.id === activeSection.id;
              const count = section.issues.length;
              return (
                <li key={section.id}>
                  <button
                    type="button"
                    aria-current={active ? "true" : undefined}
                    onClick={() => goToSection(section.id)}
                    className={cn(
                      "flex h-10 w-full items-center gap-2 rounded-field border px-3 text-left text-sm font-medium transition-colors lg:border-transparent",
                      active ? "border-primary bg-primary/10 font-semibold text-ink" : "border-border bg-surface text-muted hover:text-ink lg:bg-transparent lg:hover:bg-elevated",
                    )}
                  >
                    <span className="truncate lg:hidden">{section.shortLabel}</span>
                    <span className="hidden truncate lg:inline">{section.label}</span>
                    <span className="ml-auto">
                      {count > 0 ? (
                        <span className="font-score grid h-5 min-w-5 place-items-center rounded-full bg-warning-soft px-1.5 text-sm leading-none text-warning">
                          {count}
                          <span className="sr-only"> por revisar</span>
                        </span>
                      ) : (
                        <Check className="size-4 text-success" aria-label="Sin pendientes" />
                      )}
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="min-w-0 space-y-5">
          {sheetUrl && isSheetOpen ? <SheetViewer url={sheetUrl} onClose={() => setIsSheetOpen(false)} /> : null}

          <Card ref={editorRef} tabIndex={-1} className="scroll-mt-18 p-4 outline-none sm:p-6">
            <CardHeader title={activeSection.label} description={activeSection.description} />
            <div className="mt-5">
              <ReconcileSectionEditor sectionId={activeSection.id} result={result} issues={activeSection.issues} onChange={update} onApply={onApply} />
            </div>
          </Card>

          <div className="fixed inset-x-0 bottom-0 z-20 border-t border-border bg-surface p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] sm:static sm:border-0 sm:bg-transparent sm:p-0">
            {summary.blockingCount === 0 ? (
              <Link href={`${basePath}/submit`} className={buttonVariants({ size: "lg", className: "w-full" })}>
                Continuar al envío
                <ArrowRight aria-hidden="true" />
              </Link>
            ) : nextId ? (
              <Button size="lg" className="w-full" onClick={() => goToSection(nextId)}>
                Siguiente: {sections.find((section) => section.id === nextId)?.label}
                <ArrowRight aria-hidden="true" />
              </Button>
            ) : (
              <Link href={`${basePath}/submit`} className={buttonVariants({ size: "lg", variant: "secondary", className: "w-full" })}>
                Continuar con {summary.blockingCount} sin cuadrar
                <ArrowRight aria-hidden="true" />
              </Link>
            )}
          </div>

          <ReadingDetails confidence={result.confidence} plugins={validationPlugins} />
        </div>
      </div>
    </div>
  );
}

const CONFIDENCE_LEVEL: Record<string, { label: string; tone: BadgeTone }> = {
  high: { label: "Alta", tone: "success" },
  medium: { label: "Media", tone: "warning" },
  low: { label: "Baja", tone: "danger" },
};

const CONFIDENCE_SECTIONS: { key: ConfidenceSectionKey; label: string }[] = [
  { key: "header", label: "Datos del partido" },
  { key: "team_a", label: "Equipo A" },
  { key: "team_b", label: "Equipo B" },
  { key: "progressive_score", label: "Progresivo" },
  { key: "footer", label: "Marcador y cierre" },
];

// Background on how the sheet was read. Useful, but not part of closing it.
function ReadingDetails({ confidence, plugins }: { confidence: OcrResult["confidence"]; plugins: string[] }) {
  const score = typeof confidence?.score === "number" ? Math.round(confidence.score * 100) : null;
  const level = confidence ? (CONFIDENCE_LEVEL[confidence.level ?? ""] ?? CONFIDENCE_LEVEL.low) : null;

  return (
    <details className="group rounded-panel border border-border bg-surface">
      <summary className="flex min-h-12 list-none items-center gap-3 rounded-panel px-4 text-sm sm:px-6 [&::-webkit-details-marker]:hidden">
        <span className="font-semibold text-ink">Detalles de la lectura</span>
        {level ? (
          <Badge tone={level.tone}>
            Confianza {level.label.toLowerCase()}
            {score !== null ? ` (${score}%)` : ""}
          </Badge>
        ) : null}
        <ChevronDown className="ml-auto size-4 text-muted transition-transform duration-150 group-open:rotate-180" aria-hidden="true" />
      </summary>
      <div className="grid gap-6 border-t border-border px-4 py-5 sm:grid-cols-2 sm:px-6">
        {confidence?.sections ? (
          <div>
            <h3 className="text-sm font-semibold text-ink">Confianza por sección</h3>
            <dl className="mt-2 text-sm">
              {CONFIDENCE_SECTIONS.map(({ key, label }) => {
                const value = confidence.sections?.[key];
                if (typeof value !== "number") return null;
                return (
                  <div key={key} className="flex justify-between gap-4 py-1">
                    <dt className="text-muted">{label}</dt>
                    <dd className="font-semibold text-ink tabular-nums">{Math.round(value * 100)}%</dd>
                  </div>
                );
              })}
            </dl>
          </div>
        ) : null}
        <div>
          <h3 className="text-sm font-semibold text-ink">Revisiones aplicadas</h3>
          <p className="mt-2 text-sm leading-6 text-muted">{plugins.map(pluginLabel).join(", ")}.</p>
        </div>
      </div>
    </details>
  );
}

function pluginsFromWarnings(result: OcrResult): string[] {
  const plugins = Array.from(
    new Set((result.validation_warnings || []).map((warning) => warning.plugin).filter((plugin): plugin is string => Boolean(plugin))),
  );
  return plugins.length ? plugins : DEFAULT_REFEREE_PLUGIN_IDS;
}
