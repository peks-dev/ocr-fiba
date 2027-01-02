"use client";

import { useEffect, useMemo, useState } from "react";
import { ClipboardList, Users } from "lucide-react";

import { PointsBars } from "@/components/charts/points-bars";
import { QuarterLabel, QuarterPoints } from "@/components/charts/quarter-points";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Select } from "@/components/ui/select";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Jersey, Stat, StatRow } from "@/components/ui/stats";
import { cn } from "@/lib/cn";
import { QUARTER_SHORT_EN, REGULATION_QUARTERS } from "@/lib/quarter-breakdown";

import { formatDateLabel, playerSeries } from "./result-utils";
import { readClubStore } from "./storage";
import type { ClubStore } from "./types";

const DEFAULT_BASE_PATH = "/test/club";
const INITIAL_STORE: ClubStore = { clubName: "My Club", roster: [], games: [] };

export function PlayersClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [store, setStore] = useState<ClubStore>(INITIAL_STORE);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [isBooting, setIsBooting] = useState(true);

  useEffect(() => {
    const next = readClubStore();
    setStore(next);
    setSelectedId(next.roster[0]?.id || null);
    setIsBooting(false);
  }, []);

  const selectedPlayer = store.roster.find((player) => player.id === selectedId) || store.roster[0] || null;
  const series = useMemo(() => (selectedPlayer ? playerSeries(store.games, selectedPlayer.id) : []), [selectedPlayer, store.games]);
  const totals = useMemo(() => computePlayerTotals(series), [series]);

  if (isBooting) return <PanelSkeleton label="Loading players" />;

  if (!selectedPlayer) {
    return (
      <EmptyState
        icon={Users}
        title="No players in the roster"
        description="Capture a game to add them from the scoresheet, or add them by hand."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capture a game"
      />
    );
  }

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
      {/* A full list would push the profile below the fold on a phone. */}
      <div className="lg:hidden">
        <Select
          aria-label="Player"
          value={selectedPlayer.id}
          onValueChange={setSelectedId}
          placeholder="Choose a player"
          options={store.roster.map((player) => ({ value: player.id, label: `#${player.number} ${player.name}`, hint: gamesLabel(playerSeries(store.games, player.id).length) }))}
        />
      </div>
      <Card className="hidden overflow-hidden lg:block">
        <ul aria-label="Players" className="max-h-[calc(100dvh-16rem)] divide-y divide-border overflow-y-auto">
          {store.roster.map((player) => {
            const active = selectedPlayer.id === player.id;
            return (
              <li key={player.id}>
                <button
                  type="button"
                  aria-pressed={active}
                  onClick={() => setSelectedId(player.id)}
                  className={cn("flex w-full items-center gap-3 px-4 py-2.5 text-left transition-colors", active ? "bg-primary/10" : "hover:bg-elevated")}
                >
                  <Jersey number={player.number || "–"} active={active} />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-semibold text-ink">{player.name}</span>
                    <span className="block truncate text-sm text-muted">{[player.position, gamesLabel(playerSeries(store.games, player.id).length)].filter(Boolean).join(", ")}</span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </Card>

      <div className="min-w-0 space-y-6">
        <div className="flex items-center gap-4">
          <Jersey number={selectedPlayer.number || "–"} className="h-14 min-w-14 text-3xl" />
          <div className="min-w-0">
            <h2 className="text-2xl leading-8 font-semibold tracking-tight [overflow-wrap:anywhere] text-ink">{selectedPlayer.name}</h2>
            <p className="text-sm text-muted">{selectedPlayer.position || store.clubName}</p>
          </div>
        </div>

        {series.length === 0 ? (
          <EmptyState
            icon={ClipboardList}
            title="No games for this player yet"
            description="Their profile fills in when a scoresheet with their name is imported."
            ctaHref={`${basePath}/capture`}
            ctaLabel="Capture a game"
          />
        ) : (
          <>
            <StatRow>
              <Stat label="Games" value={series.length} />
              <Stat label="Points per game" value={totals.ppg} />
              <Stat label="Best game" value={totals.best} />
              <Stat label="Fouls per game" value={totals.fpg} />
            </StatRow>

            <div className="grid gap-6 md:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]">
              <Card className="p-5 sm:p-6">
                <CardHeader title="Points per game" />
                <PointsBars
                  games={series.map(({ game, stat }) => ({ id: game.id, points: stat.totalPoints, date: formatDateLabel(game.gameDate), opponent: game.opponent }))}
                />
              </Card>
              {totals.quarterAverages ? (
                <Card className="p-5 sm:p-6">
                  <CardHeader title="Average by quarter" />
                  <div className="mt-6">
                    <QuarterPoints
                      label="Average points by quarter"
                      items={REGULATION_QUARTERS.map((key) => ({ key, label: QUARTER_SHORT_EN[key], value: totals.quarterAverages![key as "first" | "second" | "third" | "fourth"] }))}
                    />
                  </div>
                </Card>
              ) : null}
            </div>

            <Card>
              <CardHeader title="Game log" className="p-5 pb-4 sm:px-6" />
              <div className="relative overflow-x-auto">
                <table className="w-full min-w-[34rem] text-right text-sm tabular-nums">
                  <thead>
                    <tr className="border-y border-border text-muted">
                      <th className="py-2.5 pr-3 pl-5 text-left font-medium sm:pl-6">Opponent</th>
                      <th className="px-2 font-medium">Pts</th>
                      <th className="px-2 font-medium">1P</th>
                      <th className="px-2 font-medium">2P</th>
                      <th className="px-2 font-medium">3P</th>
                      <th className="px-2 font-medium">Fouls</th>
                      {REGULATION_QUARTERS.map((key, index) => (
                        <th key={key} className={cn("px-2 font-medium", index === 3 && "pr-5 sm:pr-6")}>
                          <QuarterLabel quarter={key}>{QUARTER_SHORT_EN[key]}</QuarterLabel>
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border text-muted">
                    {series
                      .slice()
                      .reverse()
                      .map(({ game, stat }) => (
                        <tr key={`${game.id}:${stat.number}`}>
                          <td className="max-w-44 py-2.5 pr-3 pl-5 text-left sm:pl-6">
                            <span className="block truncate font-semibold text-ink">{game.opponent}</span>
                            <span className="block truncate">{formatDateLabel(game.gameDate)}</span>
                          </td>
                          <td className="font-score px-2 text-lg text-ink">{stat.totalPoints}</td>
                          <td className="px-2">{stat.onePoint}</td>
                          <td className="px-2">{stat.twoPoint}</td>
                          <td className="px-2">{stat.threePoint}</td>
                          <td className={cn("px-2", stat.foulsCount >= 5 && "font-semibold text-danger")}>{stat.foulsCount}</td>
                          {REGULATION_QUARTERS.map((key, index) => (
                            <td key={key} className={cn("px-2", index === 3 && "pr-5 sm:pr-6")}>
                              {stat.pointsByQuarter ? stat.pointsByQuarter[key].points : "–"}
                            </td>
                          ))}
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </>
        )}
      </div>
    </div>
  );
}

function gamesLabel(count: number) {
  return `${count} ${count === 1 ? "game" : "games"}`;
}

function computePlayerTotals(series: ReturnType<typeof playerSeries>) {
  const points = series.map((item) => item.stat.totalPoints);
  const fouls = series.map((item) => item.stat.foulsCount);
  const games = Math.max(series.length, 1);

  const quarterGames = series.filter((item) => Boolean(item.stat.pointsByQuarter));
  const quarterAverages =
    quarterGames.length > 0
      ? {
          first: round(quarterGames.reduce((sum, item) => sum + (item.stat.pointsByQuarter?.first.points || 0), 0) / quarterGames.length),
          second: round(quarterGames.reduce((sum, item) => sum + (item.stat.pointsByQuarter?.second.points || 0), 0) / quarterGames.length),
          third: round(quarterGames.reduce((sum, item) => sum + (item.stat.pointsByQuarter?.third.points || 0), 0) / quarterGames.length),
          fourth: round(quarterGames.reduce((sum, item) => sum + (item.stat.pointsByQuarter?.fourth.points || 0), 0) / quarterGames.length),
          gamesCount: quarterGames.length,
        }
      : null;

  return {
    ppg: round(points.reduce((sum, value) => sum + value, 0) / games),
    fpg: round(fouls.reduce((sum, value) => sum + value, 0) / games),
    best: Math.max(...points, 0),
    quarterAverages,
  };
}

function round(value: number) {
  return Math.round(value * 10) / 10;
}
