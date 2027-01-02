"use client";

import { useEffect, useMemo, useState } from "react";
import { ClipboardList } from "lucide-react";

import { QuarterLabel } from "@/components/charts/quarter-points";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Jersey, ResultBadge, Stat, StatRow } from "@/components/ui/stats";
import { cn } from "@/lib/cn";
import { QUARTER_SHORT_EN, REGULATION_QUARTERS } from "@/lib/quarter-breakdown";

import { clubQuarterFlow, clubSummary, formatDateLabel } from "./result-utils";
import { readClubStore } from "./storage";
import type { ClubStore } from "./types";

const DEFAULT_BASE_PATH = "/test/club";
const INITIAL_STORE: ClubStore = { clubName: "My Club", roster: [], games: [] };

export function OverviewClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [store, setStore] = useState<ClubStore>(INITIAL_STORE);
  const [isBooting, setIsBooting] = useState(true);

  useEffect(() => {
    setStore(readClubStore());
    setIsBooting(false);
  }, []);

  const summary = useMemo(() => clubSummary(store.games), [store.games]);
  const quarterFlow = useMemo(() => clubQuarterFlow(store.games), [store.games]);
  const wins = store.games.filter((game) => game.resultLabel === "Win").length;
  const losses = store.games.filter((game) => game.resultLabel === "Loss").length;
  const totalPoints = store.games.reduce((sum, game) => sum + game.stats.reduce((inner, stat) => inner + stat.totalPoints, 0), 0);

  if (isBooting) return <PanelSkeleton label="Loading club analysis" />;

  if (store.games.length === 0) {
    return (
      <EmptyState
        icon={ClipboardList}
        title="Import a game to build your roster"
        description="Photograph a FIBA scoresheet and choose your team. Players are added from the names on the sheet."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capture a game"
      />
    );
  }

  const leaders = [...summary].sort((a, b) => b.ppg - a.ppg).slice(0, 8);

  return (
    <div className="space-y-6">
      <StatRow>
        <Stat label="Games" value={store.games.length} />
        <Stat label="Players" value={store.roster.length} />
        <Stat label="Points per game" value={Math.round(totalPoints / store.games.length)} />
        <Stat label="Wins and losses" value={`${wins}-${losses}`} />
      </StatRow>

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]">
        <Card>
          <CardHeader title="Scoring leaders" description="Average points, and the change between older and recent games." className="p-5 pb-4 sm:px-6" />
          <table className="w-full table-fixed text-left text-sm">
            <thead>
              <tr className="border-y border-border text-muted">
                <th className="py-2.5 pr-3 pl-5 font-medium sm:pl-6">Player</th>
                <th className="w-16 px-2 py-2.5 text-right font-medium">Avg</th>
                <th className="w-24 py-2.5 pr-5 pl-2 text-right font-medium sm:w-20 sm:pr-2">Change</th>
                <th className="hidden w-24 py-2.5 pr-6 pl-2 text-right font-medium sm:table-cell">Steady</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {leaders.map((player) => (
                <tr key={`${player.number}:${player.name}`}>
                  <td className="py-2 pr-3 pl-5 sm:pl-6">
                    <span className="flex items-center gap-3">
                      <Jersey number={player.number} />
                      <span className="truncate font-semibold text-ink">{player.name}</span>
                    </span>
                  </td>
                  <td className="font-score px-2 text-right text-lg text-ink">{player.ppg}</td>
                  <td className={cn("pr-5 pl-2 text-right sm:pr-2 font-semibold tabular-nums", player.games < 2 || player.trend === 0 ? "text-muted" : player.trend > 0 ? "text-success" : "text-danger")}>
                    {player.games < 2 ? "–" : player.trend > 0 ? `+${player.trend}` : player.trend}
                  </td>
                  <td className="hidden pr-6 pl-2 text-right text-muted tabular-nums sm:table-cell">{player.games < 2 ? "–" : `${player.regularity}%`}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        {quarterFlow ? (
          <Card className="p-5 sm:p-6">
            <CardHeader title="Quarter by quarter" description="Average points, you against the opponent." />
            <table className="mt-4 w-full text-sm">
              <thead>
                <tr className="border-b border-border text-muted">
                  <th className="pb-2 text-left font-medium">
                    <span className="sr-only">Quarter</span>
                  </th>
                  <th className="pb-2 text-right font-medium">{store.clubName}</th>
                  <th className="pb-2 text-right font-medium">Opponent</th>
                  <th className="pb-2 text-right font-medium">Margin</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {quarterFlow.quarters.map((quarter) => {
                  const margin = Math.round((quarter.clubAvg - quarter.opponentAvg) * 10) / 10;
                  return (
                    <tr key={quarter.key}>
                      <td className="py-2.5 text-left">
                        <QuarterLabel quarter={quarter.key} className="text-lg">
                          {QUARTER_SHORT_EN[quarter.key]}
                        </QuarterLabel>
                      </td>
                      <td className="font-score text-right text-lg text-ink">{quarter.clubAvg}</td>
                      <td className="font-score text-right text-lg text-muted">{quarter.opponentAvg}</td>
                      <td className={cn("text-right font-semibold tabular-nums", margin > 0 ? "text-success" : margin < 0 ? "text-danger" : "text-muted")}>
                        {margin > 0 ? `+${margin}` : margin}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </Card>
        ) : null}
      </div>

      <Card>
        <CardHeader title="Recent games" className="p-5 pb-4 sm:px-6" />
        <ul className="divide-y divide-border border-t border-border">
          {store.games.slice(0, 6).map((game) => (
            <li key={game.id} className="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3.5 sm:px-6">
              <div className="min-w-0 flex-1 basis-48">
                <p className="truncate text-sm font-semibold text-ink">vs {game.opponent}</p>
                <p className="truncate text-sm text-muted">
                  {game.tournament}, {formatDateLabel(game.gameDate)}
                </p>
              </div>
              {game.quarterScores ? (
                <dl className="order-last flex w-full gap-5 text-sm sm:order-none sm:w-auto">
                  {REGULATION_QUARTERS.map((key) => {
                    const score = game.quarterScores?.[key];
                    if (!score || (score.club === null && score.opponent === null)) return null;
                    return (
                      <div key={key} className="flex items-baseline gap-1.5">
                        <dt>
                          <QuarterLabel quarter={key}>{QUARTER_SHORT_EN[key]}</QuarterLabel>
                        </dt>
                        <dd className="text-muted tabular-nums">
                          {score.club ?? "–"}-{score.opponent ?? "–"}
                        </dd>
                      </div>
                    );
                  })}
                </dl>
              ) : null}
              <div className="flex items-center gap-3">
                <span className="font-score text-xl text-ink">{game.finalScore}</span>
                <ResultBadge label={game.resultLabel} />
              </div>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
