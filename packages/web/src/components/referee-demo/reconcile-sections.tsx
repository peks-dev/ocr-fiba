import { Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";

import { QuarterLabel, isOddQuarter } from "@/components/charts/quarter-points";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeTone } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Segmented } from "@/components/ui/segmented";
import { cn } from "@/lib/cn";
import {
  buildGameFlowSummary,
  playerTablePointsTotal,
  resolveTeamQuarterBreakdown,
  sumPlayerQuarterPoints,
  type QuarterLeader,
  type QuarterScoringSummary,
} from "@/lib/quarter-breakdown";

import type { SheetSectionId } from "./sections";
import { sectionHasFieldIssue, teamForSection } from "./sections";
import type { OcrResult, QuarterKey, ReconcileIssue, Suggestion, TeamKey } from "./types";
import { NumberField, SeverityBadge, TextField } from "./ui";
import {
  addProgressiveEvent,
  insertProgressiveEvent,
  removeProgressiveEvent,
  setFinalScore,
  setHeaderField,
  setPlayerFlag,
  setPlayerFoulsText,
  setPlayerPoint,
  setPlayerTextField,
  setProgressiveEventField,
  setQuarter,
  setTeamFoul,
  setTeamName,
  setTeamCaptain,
  setWinner,
} from "./reconcile-utils";
import { teamName } from "./validation";

const QUARTERS: { key: QuarterKey; label: string }[] = [
  { key: "first", label: "1C" },
  { key: "second", label: "2C" },
  { key: "third", label: "3C" },
  { key: "fourth", label: "4C" },
  { key: "extra", label: "EX" },
];

export function ReconcileSectionEditor({
  sectionId,
  result,
  issues,
  onChange,
  onApply,
}: SectionProps & {
  sectionId: SheetSectionId;
  onApply: (suggestion: Suggestion) => void;
}) {
  return (
    <div className="space-y-6">
      <SectionIssues issues={issues} onApply={onApply} />
      <SectionFields sectionId={sectionId} result={result} issues={issues} onChange={onChange} />
    </div>
  );
}

function SectionFields({ sectionId, ...props }: SectionProps & { sectionId: SheetSectionId }) {
  if (sectionId === "footer_score") return <FooterScoreSection {...props} />;
  if (sectionId === "header") return <HeaderSection {...props} />;

  const team = teamForSection(sectionId);
  if (!team) return null;
  if (sectionId === "team_a_roster" || sectionId === "team_b_roster") return <TeamPlayersSection team={team} {...props} />;
  if (sectionId === "team_a_fouls" || sectionId === "team_b_fouls") return <TeamFoulsSection team={team} {...props} />;
  return <ProgressiveScoreSection team={team} {...props} />;
}

function SectionIssues({ issues, onApply }: { issues: ReconcileIssue[]; onApply: (suggestion: Suggestion) => void }) {
  if (issues.length === 0) return <Alert tone="success">Nada pendiente en esta sección.</Alert>;
  return (
    <ul className="divide-y divide-border rounded-card border border-border">
      {issues.map((issue) => (
        <li key={issue.id} className="flex flex-wrap items-center gap-x-4 gap-y-3 p-3.5">
          <div className="min-w-0 flex-1 basis-60">
            <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
              {/* Engine warnings cannot be rechecked here and never block the sheet. */}
              <SeverityBadge severity={issue.source === "engine" && issue.severity !== "low" ? "medium" : issue.severity} />
              <p className="text-sm font-semibold text-ink">{issue.title}</p>
            </div>
            <p className="mt-1.5 text-sm leading-5 text-muted">{issue.message}</p>
          </div>
          {issue.suggestion ? (
            <Button size="sm" variant="secondary" onClick={() => onApply(issue.suggestion!)}>
              {issue.suggestion.label}
            </Button>
          ) : null}
        </li>
      ))}
    </ul>
  );
}

function FieldGroup({ title, description, aside, children }: { title: string; description?: string; aside?: React.ReactNode; children: React.ReactNode }) {
  return (
    <section>
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="text-base font-semibold text-ink">{title}</h3>
          {description ? <p className="mt-0.5 text-sm leading-5 text-muted">{description}</p> : null}
        </div>
        {aside}
      </div>
      <div className="mt-3">{children}</div>
    </section>
  );
}

function FooterScoreSection({ result, issues, onChange }: SectionProps) {
  const teams: { key: TeamKey; name: string }[] = [
    { key: "team_a", name: teamName(result, "team_a") },
    { key: "team_b", name: teamName(result, "team_b") },
  ];
  const winner = matchWinner(result, teams[0].name, teams[1].name);

  return (
    <div className="space-y-8">
      <FieldGroup title="Puntos por cuarto y final">
        <div className="relative overflow-x-auto">
          <table className="w-full min-w-[19rem] table-fixed border-separate border-spacing-x-1.5 border-spacing-y-1.5 text-sm">
            <thead>
              <tr>
                <th className="hidden w-[28%] sm:table-cell">
                  <span className="sr-only">Equipo</span>
                </th>
                {QUARTERS.map((quarter) => (
                  <th key={quarter.key} className="pb-0.5 text-center">
                    <QuarterLabel quarter={quarter.key} className="text-base">
                      {quarter.label}
                    </QuarterLabel>
                  </th>
                ))}
                <th className="w-[19%] pb-0.5 text-center text-sm font-semibold text-ink">Final</th>
              </tr>
            </thead>
            {teams.map((team) => (
              <tbody key={team.key}>
                <tr className="sm:hidden">
                  <th colSpan={6} scope="rowgroup" className="truncate pt-2 text-left text-sm font-semibold text-ink">
                    {team.name}
                  </th>
                </tr>
                <tr>
                  <th scope="row" className="hidden truncate pr-2 text-left font-semibold text-ink sm:table-cell">
                    {team.name}
                  </th>
                  {QUARTERS.map((quarter) => (
                    <td key={quarter.key}>
                      <NumberField
                        label={`${team.name}, ${quarter.label}`}
                        labelClassName="sr-only"
                        value={result.footer?.quarters?.[quarter.key]?.[team.key] ?? null}
                        highlighted={sectionHasFieldIssue(issues, `footer.quarters.${quarter.key}.${team.key}`)}
                        onChange={(value) => onChange(setQuarter(result, quarter.key, team.key, value))}
                      />
                    </td>
                  ))}
                  <td>
                    <NumberField
                      label={`${team.name}, marcador final`}
                      labelClassName="sr-only"
                      value={result.footer?.final_score?.[team.key] ?? null}
                      highlighted={sectionHasFieldIssue(issues, `footer.final_score.${team.key}`)}
                      onChange={(value) => onChange(setFinalScore(result, team.key, value))}
                    />
                  </td>
                </tr>
              </tbody>
            ))}
          </table>
        </div>
      </FieldGroup>

      <FieldGroup title="Ganador">
        <Segmented
          aria-label="Ganador"
          value={winner || "none"}
          invalid={sectionHasFieldIssue(issues, "footer.winner")}
          onValueChange={(value) => onChange(setWinner(result, value === "none" ? "" : teamName(result, value)))}
          options={[
            { value: "team_a", label: teams[0].name },
            { value: "team_b", label: teams[1].name },
            { value: "none", label: "Sin declarar" },
          ]}
        />
      </FieldGroup>

      <GameFlow result={result} teamAName={teams[0].name} teamBName={teams[1].name} />
    </div>
  );
}

// One player per row on wide screens, a compact block on phones. Labels are
// visible on phones and become a shared header row from md up.
const ROSTER_GRID = "md:grid-cols-[3.75rem_minmax(0,1fr)_repeat(3,3.25rem)_6.5rem_3.5rem_3.5rem_2.5rem]";

function TeamPlayersSection({ team, result, issues, onChange }: SectionProps & { team: TeamKey }) {
  const players = result[team]?.players || [];
  const teamLabel = teamName(result, team);
  const label = "md:sr-only";
  return (
    <div className="space-y-8">
      <div className="grid gap-4 sm:grid-cols-2">
        <TextField label="Nombre del equipo" value={teamLabel} onChange={(value) => onChange(setTeamName(result, team, value))} />
        <TextField
          label="Capitán"
          value={result[team]?.captain || ""}
          highlighted={sectionHasFieldIssue(issues, `${team}.captain`)}
          onChange={(value) => onChange(setTeamCaptain(result, team, value))}
        />
      </div>

      {players.length === 0 ? (
        <p className="rounded-card border border-dashed border-faint/60 p-6 text-center text-sm text-muted">No se detectaron jugadores en este equipo.</p>
      ) : (
        <div>
          <div aria-hidden="true" className={cn("hidden gap-2 border-b border-border pb-2 text-center text-sm text-muted md:grid", ROSTER_GRID)}>
            <span>Dorsal</span>
            <span className="text-left">Jugador</span>
            <span>1P</span>
            <span>2P</span>
            <span>3P</span>
            <span>Faltas</span>
            <span>Titular</span>
            <span>Entró</span>
            <span>Pts</span>
          </div>
          <ul className="divide-y divide-border">
            {players.map((player, index) => {
              const base = `${team}.players[${index}]`;
              const enteredIssue = sectionHasFieldIssue(issues, `${base}.entered`);
              return (
                // Index key: rows never reorder, and a key built from the jersey
                // number would remount the input on every keystroke.
                <li key={index} className={cn("grid grid-cols-4 items-end gap-x-2 gap-y-3 py-4 md:items-center md:py-1.5", ROSTER_GRID)}>
                  <TextField
                    label="Dorsal"
                    labelClassName={label}
                    inputMode="numeric"
                    inputClassName="font-score px-2 text-center text-lg sm:text-lg"
                    value={player.number == null ? "" : String(player.number)}
                    highlighted={sectionHasFieldIssue(issues, `${base}.number`) || sectionHasFieldIssue(issues, `${team}.players`)}
                    onChange={(value) => onChange(setPlayerTextField(result, team, index, "number", value))}
                  />
                  <TextField
                    label="Jugador"
                    labelClassName={label}
                    className="col-span-3 md:col-span-1"
                    value={player.name || ""}
                    highlighted={sectionHasFieldIssue(issues, `${base}.name`)}
                    onChange={(value) => onChange(setPlayerTextField(result, team, index, "name", value))}
                  />
                  <NumberField label="1P" labelClassName={label} value={player.points?.one_point ?? null} onChange={(value) => onChange(setPlayerPoint(result, team, index, "one_point", value))} />
                  <NumberField label="2P" labelClassName={label} value={player.points?.two_point ?? null} onChange={(value) => onChange(setPlayerPoint(result, team, index, "two_point", value))} />
                  <NumberField label="3P" labelClassName={label} value={player.points?.three_point ?? player.points?.tree_point ?? null} onChange={(value) => onChange(setPlayerPoint(result, team, index, "three_point", value))} />
                  <TextField
                    label="Faltas"
                    labelClassName={label}
                    inputClassName="px-2"
                    value={(player.fouls || []).join(" ")}
                    highlighted={sectionHasFieldIssue(issues, `${base}.fouls`)}
                    onChange={(value) => onChange(setPlayerFoulsText(result, team, index, value))}
                  />
                  <div className="col-span-4 flex items-center gap-6 md:contents">
                    <PlayerFlag label="Titular" checked={Boolean(player.started)} onChange={(value) => onChange(setPlayerFlag(result, team, index, "started", value))} />
                    <PlayerFlag label="Entró a jugar" checked={Boolean(player.entered)} highlighted={enteredIssue} onChange={(value) => onChange(setPlayerFlag(result, team, index, "entered", value))} />
                    <p className="ml-auto text-sm text-muted md:ml-0 md:text-center">
                      <span className="font-score text-lg text-ink">{playerTablePointsTotal(player)}</span>
                      <span className="md:sr-only"> pts</span>
                    </p>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      )}

      <TeamQuarterBreakdown result={result} team={team} />
    </div>
  );
}

function PlayerFlag({ label, checked, onChange, highlighted = false }: { label: string; checked: boolean; onChange: (value: boolean) => void; highlighted?: boolean }) {
  return (
    <label className={cn("flex min-h-9 items-center gap-2 rounded-field text-sm text-ink md:justify-center", highlighted && "bg-warning-soft px-2 md:px-0")}>
      <Checkbox checked={checked} onCheckedChange={(value) => onChange(value === true)} />
      <span className="md:sr-only">{label}</span>
    </label>
  );
}

function TeamFoulsSection({ team, result, issues, onChange }: SectionProps & { team: TeamKey }) {
  const fouls = result[team]?.team_fouls_quarters || [];
  return (
    <div className="grid max-w-md grid-cols-4 gap-3">
      {QUARTERS.slice(0, 4).map((quarter, quarterIndex) => (
        <NumberField
          key={quarter.key}
          label={quarter.label}
          labelClassName={cn("text-center font-score text-base", isOddQuarter(quarter.key) ? "text-pen-odd" : "text-pen-even")}
          value={fouls[quarterIndex] ?? null}
          highlighted={sectionHasFieldIssue(issues, `${team}.team_fouls_quarters[${quarterIndex}]`)}
          onChange={(value) => onChange(setTeamFoul(result, team, quarterIndex, value))}
        />
      ))}
    </div>
  );
}

const EVENT_GRID = "grid grid-cols-[1.75rem_repeat(4,minmax(0,1fr))_2.75rem] gap-1.5 sm:gap-2";

function ProgressiveScoreSection({ team, result, issues, onChange }: SectionProps & { team: TeamKey }) {
  const events = result.progressive_score?.[team] || [];
  const suspiciousIndexes = collectSuspiciousProgressiveIndices(issues);
  // An issue on the whole list is only worth painting when no event is singled out.
  const highlightAll = suspiciousIndexes.size === 0 && sectionHasFieldIssue(issues, `progressive_score.${team}`);

  return (
    <FieldGroup title={`${events.length} ${events.length === 1 ? "anotación" : "anotaciones"}`} description="En el orden de la hoja. Las dudosas están resaltadas.">
      {events.length > 0 ? (
        <div aria-hidden="true" className={cn(EVENT_GRID, "border-b border-border pb-2 text-center text-sm text-muted")}>
          <span />
          <span>Dorsal</span>
          <span>Marcador</span>
          <span>Puntos</span>
          <span>Cuarto</span>
          <span />
        </div>
      ) : null}
      <ol>
        {events.map((event, index) => {
          const highlighted = highlightAll || suspiciousIndexes.has(index);
          const startsPeriod = index > 0 && event.period !== events[index - 1].period;
          const row = `Anotación ${index + 1}`;
          return (
            // Index key for the same reason as the roster rows.
            <li key={index} className={cn(EVENT_GRID, "items-center py-1", startsPeriod && "mt-1 border-t-2 border-ink/50 pt-2", highlighted && "rounded-field bg-warning-soft")}>
              <span className="text-center text-sm text-muted tabular-nums">{index + 1}</span>
              <TextField
                label={`${row}, dorsal`}
                labelClassName="sr-only"
                inputMode="numeric"
                inputClassName="font-score px-2 text-center text-lg sm:text-lg"
                value={event.player_number == null ? "" : String(event.player_number)}
                highlighted={highlighted}
                onChange={(value) => onChange(setProgressiveEventField(result, team, index, "player_number", value))}
              />
              <NumberField
                label={`${row}, marcador`}
                labelClassName="sr-only"
                value={event.running_score ?? null}
                highlighted={highlighted}
                onChange={(value) => onChange(setProgressiveEventField(result, team, index, "running_score", value))}
              />
              <NumberField label={`${row}, puntos`} labelClassName="sr-only" value={event.points ?? null} onChange={(value) => onChange(setProgressiveEventField(result, team, index, "points", value))} />
              <NumberField label={`${row}, cuarto`} labelClassName="sr-only" value={event.period ?? null} onChange={(value) => onChange(setProgressiveEventField(result, team, index, "period", value))} />
              <Button variant="ghost" size="icon" aria-label={`Eliminar anotación ${index + 1}`} className="hover:bg-danger-soft hover:text-danger" onClick={() => removeEvent(index)}>
                <Trash2 aria-hidden="true" />
              </Button>
            </li>
          );
        })}
      </ol>
      <Button variant="secondary" className="mt-4 w-full" onClick={() => onChange(addProgressiveEvent(result, team))}>
        <Plus aria-hidden="true" />
        Agregar anotación
      </Button>
    </FieldGroup>
  );

  function removeEvent(index: number) {
    const removed = events[index];
    onChange(removeProgressiveEvent(result, team, index));
    toast.success(`Anotación ${index + 1} eliminada.`, {
      // Applied to the current sheet, so edits made in between are kept.
      action: { label: "Deshacer", onClick: () => onChange((current) => insertProgressiveEvent(current, team, index, removed)) },
    });
  }
}

function HeaderSection({ result, issues, onChange }: SectionProps) {
  const header = result.header || {};
  const field = (key: "league" | "tournament" | "date" | "time" | "first_judge" | "second_judge", label: string) => (
    <TextField label={label} value={header[key] || ""} highlighted={sectionHasFieldIssue(issues, `header.${key}`)} onChange={(value) => onChange(setHeaderField(result, key, value))} />
  );
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {field("league", "Liga")}
      {field("tournament", "Torneo")}
      {field("date", "Fecha")}
      {field("time", "Hora")}
      {field("first_judge", "Árbitro 1")}
      {field("second_judge", "Árbitro 2")}
    </div>
  );
}

type SectionProps = {
  result: OcrResult;
  issues: ReconcileIssue[];
  onChange: (next: OcrResult | ((current: OcrResult) => OcrResult)) => void;
};

function collectSuspiciousProgressiveIndices(issues: ReconcileIssue[]): Set<number> {
  const suspiciousIndexes = new Set<number>();
  for (const issue of issues) {
    const details = issue.warning?.details;
    if (!details) continue;
    if (Array.isArray(details.event_indices)) {
      for (const idx of details.event_indices) {
        if (typeof idx === "number") suspiciousIndexes.add(idx);
      }
    }
    for (const list of [details.invalid_jumps, details.events]) {
      if (!Array.isArray(list)) continue;
      for (const item of list) {
        if (item && typeof item === "object" && "index" in item && typeof item.index === "number") {
          suspiciousIndexes.add(item.index);
        }
      }
    }
  }
  return suspiciousIndexes;
}

function matchWinner(result: OcrResult, teamAName: string, teamBName: string): TeamKey | "" {
  const winner = typeof result.footer?.winner === "string" ? result.footer.winner.trim().toLowerCase() : "";
  if (!winner) return "";
  if (winner === teamAName.toLowerCase() || winner === "team_a" || winner === "a") return "team_a";
  if (winner === teamBName.toLowerCase() || winner === "team_b" || winner === "b") return "team_b";
  return "";
}

function GameFlow({ result, teamAName, teamBName }: { result: OcrResult; teamAName: string; teamBName: string }) {
  const flow = buildGameFlowSummary(result);
  const hasAnyScore = flow.quarters.some((q) => q.teamAPoints !== null || q.teamBPoints !== null);
  if (!hasAnyScore) return null;

  return (
    <FieldGroup
      title="Desarrollo del partido"
      description="Se calcula con los cuartos y el progresivo."
      aside={
        flow.leadChanges > 0 ? (
          <Badge>
            {flow.leadChanges} {flow.leadChanges === 1 ? "cambio de líder" : "cambios de líder"}
          </Badge>
        ) : null
      }
    >
      <ul className="divide-y divide-border border-y border-border text-sm">
        {flow.quarters.map((q) => (
          <li key={q.key} className="grid grid-cols-[2.25rem_minmax(0,1fr)_auto] gap-x-3 py-2.5">
            <QuarterLabel quarter={q.key} className="text-base">
              {QUARTERS.find((quarter) => quarter.key === q.key)?.label ?? q.label}
            </QuarterLabel>
            <div className="min-w-0 space-y-0.5 text-muted">
              {q.leaderA.length > 0 ? (
                <p>
                  <span className="font-medium text-ink">{teamAName}</span> {formatLeaders(q.leaderA)}
                </p>
              ) : null}
              {q.leaderB.length > 0 ? (
                <p>
                  <span className="font-medium text-ink">{teamBName}</span> {formatLeaders(q.leaderB)}
                </p>
              ) : null}
            </div>
            <div className="text-right">
              <p className="font-score text-base text-ink">
                {q.teamAPoints ?? "–"}-{q.teamBPoints ?? "–"}
              </p>
              {q.teamACumulative !== null && q.teamBCumulative !== null ? (
                <p className="text-muted tabular-nums">
                  {q.teamACumulative}-{q.teamBCumulative}
                </p>
              ) : null}
            </div>
          </li>
        ))}
      </ul>
    </FieldGroup>
  );
}

function TeamQuarterBreakdown({ result, team }: { result: OcrResult; team: TeamKey }) {
  const players = result[team]?.players || [];
  if (players.length === 0) return null;

  const { playersByIndex, summary } = resolveTeamQuarterBreakdown(result, team);
  const showExtra =
    playersByIndex.some((pbq) => (pbq?.extra.points || 0) > 0) ||
    Boolean(summary.quarter_leaders?.extra?.leaders.length);
  const columns = showExtra ? QUARTERS : QUARTERS.filter((q) => q.key !== "extra");
  const badge = summaryBadge(summary);
  const unassignedReasons = formatUnassignedReasons(summary);

  return (
    <FieldGroup title="Puntos por cuarto" description="Se calcula con el progresivo. “Tabla” es la suma de 1P, 2P y 3P." aside={<Badge tone={badge.tone}>{badge.label}</Badge>}>
      {summary.status === "unavailable" ? (
        <Alert>
          {summary.quarters_complete
            ? "Faltan anotaciones en el progresivo para repartir los puntos por cuarto."
            : "Completa los cuatro cuartos de este equipo en “Marcador y cierre” para ver el reparto."}
        </Alert>
      ) : (
        <div className="relative overflow-x-auto">
          <table className="w-full min-w-[27rem] text-right text-sm tabular-nums">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="w-10 py-2 pr-2 text-center font-medium">#</th>
                <th className="py-2 pr-3 text-left font-medium">Jugador</th>
                {columns.map((q) => (
                  <th key={q.key} className="w-10 px-2 py-2">
                    <QuarterLabel quarter={q.key}>{q.label}</QuarterLabel>
                  </th>
                ))}
                <th className="w-14 px-2 py-2 font-medium">Total</th>
                <th className="w-14 px-2 py-2 font-medium">Tabla</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {players.map((player, idx) => {
                const pbq = playersByIndex[idx];
                const progTotal = pbq ? sumPlayerQuarterPoints(pbq) : null;
                const tableTotal = playerTablePointsTotal(player);
                const mismatch = progTotal !== null && progTotal !== tableTotal;
                return (
                  <tr key={idx} className={cn(mismatch && "bg-warning-soft")}>
                    <td className="font-score py-2 pr-2 text-center text-base text-ink">{player.number ?? "–"}</td>
                    <td className="max-w-40 truncate py-2 pr-3 text-left text-ink">{player.name || "Sin nombre"}</td>
                    {columns.map((q) => (
                      <td key={q.key} className="px-2 py-2 text-muted">
                        {pbq ? pbq[q.key].points : "–"}
                      </td>
                    ))}
                    <td className={cn("px-2 py-2 font-semibold", mismatch ? "text-warning" : "text-ink")}>{progTotal ?? "–"}</td>
                    <td className={cn("px-2 py-2", mismatch ? "font-semibold text-warning" : "text-muted")}>{tableTotal}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {unassignedReasons.length > 0 ? (
        <Alert tone="warning" className="mt-3">
          {summary.unassigned_points > 0 ? `${summary.unassigned_points} puntos sin asignar: ` : "Observaciones: "}
          {unassignedReasons.join(", ")}.
        </Alert>
      ) : null}
    </FieldGroup>
  );
}

function formatLeaders(leaders: QuarterLeader[]): string {
  return leaders
    .map((leader) => `#${leader.player_number ?? "?"}${leader.name ? ` ${leader.name}` : ""} (${leader.points})`)
    .join(", ");
}

function summaryBadge(summary: QuarterScoringSummary): { label: string; tone: BadgeTone } {
  if (summary.status === "complete") return { label: "Completo", tone: "success" };
  if (summary.status === "partial") return { label: "Parcial", tone: "warning" };
  return { label: "No disponible", tone: "neutral" };
}

function formatUnassignedReasons(summary: QuarterScoringSummary): string[] {
  const parts: string[] = [];
  const reasons = summary.unassigned_points_by_reason;
  if (reasons.null_player > 0) parts.push(`${reasons.null_player} pts sin dorsal`);
  if (reasons.ghost_player > 0) parts.push(`${reasons.ghost_player} pts dorsal fuera de roster`);
  if (reasons.duplicate_jersey > 0) parts.push(`${reasons.duplicate_jersey} pts dorsal duplicado`);
  if (reasons.unknown_period > 0) parts.push(`${reasons.unknown_period} pts sin periodo`);
  if (summary.invalid_step_events > 0) {
    parts.push(`${summary.invalid_step_events} ${summary.invalid_step_events === 1 ? "salto inválido" : "saltos inválidos"}`);
  }
  return parts;
}
