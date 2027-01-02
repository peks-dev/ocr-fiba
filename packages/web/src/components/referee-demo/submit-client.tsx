"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ChevronDown, CircleCheck, Send } from "lucide-react";
import { toast } from "sonner";

import { Alert } from "@/components/ui/alert";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { PanelSkeleton } from "@/components/ui/skeleton";

import { readDraft } from "./draft";
import { createSubmission } from "./league-store";
import { buildSubmissionPayload } from "./reconcile-utils";
import { computeReconciliation, finalScore, teamName } from "./validation";
import type { OcrResult } from "./types";
import { Scoreboard, StatusLine, TextField } from "./ui";

const DEFAULT_BASE_PATH = "/test/referee";

export function SubmitClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [runId, setRunId] = useState<string | null>(null);
  const [result, setResult] = useState<OcrResult | null>(null);
  const [isBooting, setIsBooting] = useState(true);
  const [league, setLeague] = useState("");
  const [gameDate, setGameDate] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [sent, setSent] = useState(false);

  useEffect(() => {
    const draft = readDraft();
    if (draft) {
      setRunId(draft.runId);
      setResult(draft.result);
      setLeague(draft.result.header?.league || draft.result.header?.tournament || "");
      setGameDate(draft.result.header?.date || "");
    }
    setIsBooting(false);
  }, []);

  const summary = useMemo(() => (result ? computeReconciliation(result) : null), [result]);

  async function send() {
    if (!result || !runId) return;
    setIsSending(true);
    try {
      const payload = buildSubmissionPayload(result, runId);
      payload.league = league.trim() || payload.league;
      payload.game_date = gameDate.trim() || payload.game_date;
      await createSubmission(payload);
      setSent(true);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "No se pudo enviar el partido a la liga.");
    } finally {
      setIsSending(false);
    }
  }

  if (isBooting) return <PanelSkeleton label="Cargando el acta" />;

  if (!result || !runId || !summary) {
    return (
      <EmptyState
        icon={Send}
        title="No hay un acta para enviar"
        description="Captura un acta y corrígela antes de enviarla a la liga."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capturar un acta"
      />
    );
  }

  const scoreboard = (
    <Scoreboard teamA={teamName(result, "team_a")} teamB={teamName(result, "team_b")} scoreA={finalScore(result, "team_a")} scoreB={finalScore(result, "team_b")} />
  );

  if (sent) {
    return (
      <Card className="mx-auto max-w-xl p-5 sm:p-8">
        <p role="status" className="mb-6 flex items-center justify-center gap-2 text-lg font-semibold text-success">
          <CircleCheck className="size-5" aria-hidden="true" />
          La liga recibió el partido
        </p>
        {scoreboard}
        <div className="mt-8 flex flex-col gap-2 sm:flex-row">
          <Link href={`${basePath}/capture`} className={buttonVariants({ size: "lg", className: "flex-1" })}>
            Capturar otra acta
          </Link>
          <Link href={`${basePath}/league`} className={buttonVariants({ size: "lg", variant: "secondary", className: "flex-1" })}>
            Ver en la liga
          </Link>
        </div>
      </Card>
    );
  }

  return (
    <div className="mx-auto max-w-xl space-y-5 pb-24 sm:pb-0">
      <Card className="px-4 py-5 sm:p-6">
        {scoreboard}
        <dl className="mt-5 divide-y divide-border border-t border-border text-sm">
          <div className="flex justify-between gap-4 py-3">
            <dt className="text-muted">Ganador</dt>
            <dd className="text-right font-semibold text-ink">{result.footer?.winner || "Sin declarar"}</dd>
          </div>
          <div className="flex items-center justify-between gap-4 pt-3">
            <dt className="text-muted">Estado</dt>
            <dd>
              <StatusLine status={summary.status} blockingCount={summary.blockingCount} />
            </dd>
          </div>
        </dl>
        {summary.blockingCount > 0 ? (
          <Alert
            tone="warning"
            className="mt-4"
            action={
              <Link href={`${basePath}/reconcile`} className={buttonVariants({ size: "sm", variant: "secondary" })}>
                Corregir
              </Link>
            }
          >
            Puedes enviarla así, pero la liga la verá marcada con observaciones.
          </Alert>
        ) : null}
      </Card>

      <Card className="p-4 sm:p-6">
        <CardHeader title="Datos de liga" description="Confirma cómo se archivará el partido." />
        <div className="mt-5 grid gap-4 sm:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
          <TextField value={league} onChange={setLeague} label="Liga o torneo" placeholder="Liga municipal" />
          <TextField value={gameDate} onChange={setGameDate} label="Fecha" placeholder="2026-06-13" />
        </div>
        <details className="group mt-5 border-t border-border pt-2">
          <summary className="flex min-h-11 list-none items-center rounded-field text-sm font-medium text-muted [&::-webkit-details-marker]:hidden">
            Ver los datos que se envían
            <ChevronDown className="ml-auto size-4 transition-transform duration-150 group-open:rotate-180" aria-hidden="true" />
          </summary>
          <pre className="mt-2 max-h-80 overflow-auto rounded-card bg-inverse p-4 font-mono text-xs leading-5 text-inverse-foreground">
            {JSON.stringify(buildPreview(result, runId, league, gameDate), null, 2)}
          </pre>
        </details>
      </Card>

      <div className="fixed inset-x-0 bottom-0 z-20 border-t border-border bg-surface p-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] sm:static sm:border-0 sm:bg-transparent sm:p-0">
        <Button size="lg" loading={isSending} onClick={send} className="w-full">
          {isSending ? "Enviando a la liga" : "Enviar a la liga"}
        </Button>
      </div>
    </div>
  );
}

function buildPreview(result: OcrResult, runId: string, league: string, gameDate: string) {
  const payload = buildSubmissionPayload(result, runId);
  return {
    ...payload,
    league: league.trim() || payload.league,
    game_date: gameDate.trim() || payload.game_date,
    payload_json: "<JSON completo del acta>",
  };
}
