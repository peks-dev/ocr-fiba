import { QuarterPoints } from "@/components/charts/quarter-points";
import { Jersey, ResultBadge, Stat, StatRow } from "@/components/ui/stats";
import { ALL_QUARTERS, QUARTER_SHORT_EN, REGULATION_QUARTERS } from "@/lib/quarter-breakdown";

import { getPlayerInsight } from "./result-utils";
import type { SavedSinglePlayerGame } from "./types";

export function GameDetail({ game, footer }: { game: SavedSinglePlayerGame; footer?: React.ReactNode }) {
  const { player } = game;
  const participation = player.started ? "Started" : player.entered ? "Came off the bench" : "Did not enter";

  return (
    <div>
      <div className="flex items-start gap-3">
        <Jersey number={player.number} className="h-12 min-w-12 text-2xl" />
        <div className="min-w-0 flex-1">
          <h3 className="text-xl leading-7 font-semibold tracking-tight [overflow-wrap:anywhere] text-ink">{player.name}</h3>
          <p className="text-sm text-muted">
            {player.teamName}, {participation.toLowerCase()}
          </p>
        </div>
        <ResultBadge label={game.resultLabel} />
      </div>

      <StatRow className="mt-5">
        <Stat label="Points" value={player.totalPoints} />
        <Stat label="Fouls" value={player.foulsCount} />
        <Stat label="From three" value={player.threePoint * 3} hint={`${player.threePoint} made`} />
        <Stat label="Free throws" value={player.onePoint} hint={`${player.twoPoint} two-pointers`} />
      </StatRow>

      {player.pointsByQuarter ? (
        <div className="mt-6">
          <h4 className="mb-2 text-sm font-semibold text-ink">Points by quarter</h4>
          <QuarterPoints
            label="Points by quarter"
            items={((player.pointsByQuarter.extra?.points || 0) > 0 ? ALL_QUARTERS : REGULATION_QUARTERS).map((key) => ({
              key,
              label: QUARTER_SHORT_EN[key],
              value: player.pointsByQuarter![key].points,
              note: formatShotTags(player.pointsByQuarter![key]),
            }))}
          />
        </div>
      ) : null}

      <p className="mt-6 text-sm leading-6 text-pretty text-ink">{getPlayerInsight(player)}</p>

      <p className="mt-4 border-t border-border pt-4 text-sm text-muted">
        <span className="font-medium text-ink">
          {game.teamName} {game.finalScore} {game.opponent}
        </span>
        <br />
        {game.tournament}, {game.gameDate}
      </p>

      {footer ? <div className="mt-5">{footer}</div> : null}
    </div>
  );
}

function formatShotTags(bucket: { one_point: number; two_point: number; three_point: number }): string {
  const parts: string[] = [];
  if (bucket.one_point > 0) parts.push(`${bucket.one_point}×1`);
  if (bucket.two_point > 0) parts.push(`${bucket.two_point}×2`);
  if (bucket.three_point > 0) parts.push(`${bucket.three_point}×3`);
  return parts.join(" ");
}
