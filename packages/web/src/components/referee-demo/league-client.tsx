"use client";

import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Trophy } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";

import { listSubmissions } from "./league-store";
import type { LeagueRecord } from "./types";

export function LeagueClient() {
  const [records, setRecords] = useState<LeagueRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      setRecords(await listSubmissions());
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudieron cargar los partidos.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <Card>
      <CardHeader
        className="p-5 pb-4 sm:px-6"
        title="Partidos recibidos"
        description="Lo que la liga ve de cada acta enviada."
        action={
          <Button variant="secondary" size="sm" onClick={load} loading={isLoading}>
            {isLoading ? null : <RefreshCw aria-hidden="true" />}
            Actualizar
          </Button>
        }
      />

      {error ? (
        <div className="px-5 pb-5 sm:px-6 sm:pb-6">
          <Alert tone="danger">{error}</Alert>
        </div>
      ) : null}

      {isLoading && records.length === 0 ? (
        <div className="space-y-3 px-5 pb-6 sm:px-6" role="status">
          <span className="sr-only">Cargando partidos</span>
          <Skeleton className="h-14" />
          <Skeleton className="h-14" />
          <Skeleton className="h-14" />
        </div>
      ) : null}

      {!error && !isLoading && records.length === 0 ? (
        <div className="px-5 pb-5 sm:px-6 sm:pb-6">
          <EmptyState icon={Trophy} title="Aún no hay partidos" description="Cuando envíes un acta a la liga aparecerá en esta lista." ctaHref="/test/referee/capture" ctaLabel="Capturar un acta" />
        </div>
      ) : null}

      {records.length > 0 ? (
        <ul className="divide-y divide-border border-t border-border">
          {records.map((record) => {
            const f = record.fields;
            const pending = typeof f.warnings_remaining === "number" ? f.warnings_remaining : 0;
            return (
              <li key={record.id} className="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3.5 sm:px-6">
                <div className="min-w-0 flex-1 basis-56">
                  <p className="text-sm font-semibold [overflow-wrap:anywhere] text-ink">
                    {f.team_a || "Equipo A"} vs {f.team_b || "Equipo B"}
                  </p>
                  <p className="truncate text-sm text-muted">{[f.league, f.game_date].filter(Boolean).join(", ") || "Sin datos de liga"}</p>
                </div>
                <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
                  <span className="font-score text-xl text-ink">{f.final_score || "–"}</span>
                  {f.winner ? <span className="text-sm text-muted">Gana {f.winner}</span> : null}
                  {f.reconcile_status === "cuadrada" ? (
                    <Badge tone="success">Cuadrada</Badge>
                  ) : (
                    <Badge tone="warning">{pending > 0 ? `${pending} sin cuadrar` : "Con observaciones"}</Badge>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      ) : null}
    </Card>
  );
}
