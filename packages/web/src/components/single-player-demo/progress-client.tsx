"use client";

import { useEffect, useMemo, useState } from "react";
import { ArrowDown, ArrowRight, ArrowUp, TrendingUp } from "lucide-react";

import { PointsBars } from "@/components/charts/points-bars";
import { QuarterPoints } from "@/components/charts/quarter-points";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Segmented } from "@/components/ui/segmented";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Stat, StatRow } from "@/components/ui/stats";
import { cn } from "@/lib/cn";
import { ALL_QUARTERS, QUARTER_SHORT_EN, REGULATION_QUARTERS } from "@/lib/quarter-breakdown";

import { readSavedGames } from "./storage";
import {
  computeSummary,
  computeTrend,
  PERIOD_OPTIONS,
  selectPeriodGames,
  sortChronologically,
  type GamesPeriod,
  type TrendDelta,
} from "./stats-utils";
import type { SavedSinglePlayerGame } from "./types";

const DEFAULT_BASE_PATH = "/test/player";

export function ProgressClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [games, setGames] = useState<SavedSinglePlayerGame[]>([]);
  const [period, setPeriod] = useState<GamesPeriod>("5");
  const [isBooting, setIsBooting] = useState(true);

  useEffect(() => {
    setGames(readSavedGames());
    setIsBooting(false);
  }, []);

  const periodGames = useMemo(() => selectPeriodGames(games, period), [games, period]);
  const summary = useMemo(() => computeSummary(periodGames), [periodGames]);
  const pointsTrend = useMemo(() => computeTrend(periodGames, (game) => game.player.totalPoints), [periodGames]);
  const foulsTrend = useMemo(() => computeTrend(periodGames, (game) => game.player.foulsCount), [periodGames]);
  const chronologicalGames = useMemo(() => sortChronologically(periodGames), [periodGames]);

  if (isBooting) return <PanelSkeleton label="Loading your progress" />;

  if (games.length === 0) {
    return (
      <EmptyState
        icon={TrendingUp}
        title="Save a game to see your averages"
        description="Each scoresheet you save adds to your points, fouls and quarter-by-quarter trends."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capture a game"
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-muted">
          {summary.games} {summary.games === 1 ? "game" : "games"} saved in this browser
        </p>
        <Segmented aria-label="Period" value={period} onValueChange={setPeriod} options={PERIOD_OPTIONS} className="w-full shrink-0 sm:w-auto" />
      </div>

      <StatRow>
        <Stat label="Points per game" value={summary.pointsPerGame} />
        <Stat label="Fouls per game" value={summary.foulsPerGame} />
        <Stat label="Threes per game" value={summary.threesPerGame} />
        <Stat label="Wins and losses" value={`${summary.wins}-${summary.losses}`} />
      </StatRow>

      <div className="grid gap-6 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]">
        <Card className="p-5 sm:p-6">
          <CardHeader title="Points per game" description="In the order you saved them." />
          <PointsBars
            games={chronologicalGames.map((game) => ({ id: game.id, points: game.player.totalPoints, date: game.gameDate, opponent: game.opponent }))}
          />
        </Card>

        <Card className="p-5 sm:p-6">
          <CardHeader title="Are you improving?" description="Older half of the period against the recent half." />
          <dl className="mt-3 divide-y divide-border">
            <TrendRow title="Scoring" unit="points" trend={pointsTrend} />
            <TrendRow title="Fouls" unit="fouls" trend={foulsTrend} positiveWhenLower />
          </dl>

          {summary.pointsShare ? <PointsShare share={summary.pointsShare} /> : null}
        </Card>
      </div>

      {summary.quarterAverages ? (
        <Card className="p-5 sm:p-6">
          <CardHeader
            title="Average points by quarter"
            description={`From ${summary.quarterAverages.gamesWithQuarters} ${summary.quarterAverages.gamesWithQuarters === 1 ? "game" : "games"} with a readable running score.`}
          />
          <div className="mt-4 max-w-2xl">
            <QuarterPoints
              label="Average points by quarter"
              items={(summary.quarterAverages.extra > 0 ? ALL_QUARTERS : REGULATION_QUARTERS).map((key) => ({
                key,
                label: QUARTER_SHORT_EN[key],
                value: summary.quarterAverages![key],
              }))}
            />
          </div>
        </Card>
      ) : null}
    </div>
  );
}

function TrendRow({ title, unit, trend, positiveWhenLower = false }: { title: string; unit: string; trend: TrendDelta | null; positiveWhenLower?: boolean }) {
  if (!trend) {
    return (
      <div className="py-3">
        <dt className="text-sm font-semibold text-ink">{title}</dt>
        <dd className="text-sm text-muted">Save one more game to compare.</dd>
      </div>
    );
  }

  const isFlat = trend.delta === 0;
  const isGood = positiveWhenLower ? trend.delta < 0 : trend.delta > 0;
  const Icon = isFlat ? ArrowRight : trend.delta > 0 ? ArrowUp : ArrowDown;

  return (
    <div className="flex items-center justify-between gap-3 py-3">
      <div>
        <dt className="text-sm font-semibold text-ink">{title}</dt>
        <dd className="text-sm text-muted">
          {trend.previous} to {trend.recent} per game
        </dd>
      </div>
      <dd className={cn("flex items-center gap-1 text-sm font-semibold", isFlat ? "text-muted" : isGood ? "text-success" : "text-danger")}>
        <Icon className="size-4" aria-hidden="true" />
        {isFlat ? "No change" : `${Math.abs(trend.delta)} ${unit} ${trend.delta > 0 ? "more" : "fewer"}`}
      </dd>
    </div>
  );
}

// Shot value is ordered, so the three parts are steps of one hue.
function PointsShare({ share }: { share: { one: number; two: number; three: number } }) {
  const parts = [
    { key: "one", label: "Free throws", value: share.one, className: "bg-pen-even/35" },
    { key: "two", label: "Two-pointers", value: share.two, className: "bg-pen-even/65" },
    { key: "three", label: "Three-pointers", value: share.three, className: "bg-pen-even" },
  ];
  return (
    <div className="mt-3 border-t border-border pt-5">
      <h3 className="text-sm font-semibold text-ink">Where your points come from</h3>
      <div className="mt-3 flex h-3 gap-0.5 overflow-hidden rounded-[4px]" aria-hidden="true">
        {parts.map((part) => (part.value > 0 ? <div key={part.key} className={part.className} style={{ flexGrow: part.value, flexBasis: 0 }} /> : null))}
      </div>
      <dl className="mt-3 space-y-1.5 text-sm">
        {parts.map((part) => (
          <div key={part.key} className="flex items-center gap-2.5">
            <span className={cn("size-2.5 rounded-[2px]", part.className)} aria-hidden="true" />
            <dt className="text-muted">{part.label}</dt>
            <dd className="font-score ml-auto text-base text-ink">{part.value}%</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
