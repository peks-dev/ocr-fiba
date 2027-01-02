import { cn } from "@/lib/cn";

export type PointsBar = { id: string; points: number; date: string; opponent: string };

// Points per game, oldest to newest, against the average of the same games.
// Exact values are always reachable: direct labels while they fit, the tooltip
// on hover or focus, and the screen-reader text of every bar.
export function PointsBars({ games, averageLabel = "Average" }: { games: PointsBar[]; averageLabel?: string }) {
  const max = Math.max(...games.map((game) => game.points), 1);
  const average = Math.round((games.reduce((sum, game) => sum + game.points, 0) / Math.max(games.length, 1)) * 10) / 10;
  const showValues = games.length <= 12;

  return (
    <figure className="mt-6">
      <div className="relative h-44 border-b border-faint sm:h-52">
        <ol className="absolute inset-x-0 top-6 bottom-0 z-10 flex items-end gap-1 sm:gap-2">
          {games.map((game, index) => (
            <li key={game.id} tabIndex={0} className="group relative flex h-full min-w-0 flex-1 items-end justify-center rounded-field">
              <div
                className="relative w-full max-w-10 rounded-t-[4px] bg-pen-even transition-opacity group-hover:opacity-80"
                style={{ height: game.points > 0 ? `${(game.points / max) * 100}%` : "2px" }}
              >
                {showValues ? <span className="font-score absolute -top-5 left-1/2 -translate-x-1/2 bg-surface px-1 text-base leading-none text-ink">{game.points}</span> : null}
              </div>
              <div
                className={cn(
                  "pointer-events-none absolute top-0 z-10 hidden rounded-field bg-inverse px-2.5 py-1.5 text-left text-xs whitespace-nowrap text-inverse-foreground shadow-lg group-hover:block group-focus-visible:block",
                  index < games.length / 2 ? "left-0" : "right-0",
                )}
              >
                <span className="block font-semibold">{game.points} points</span>
                <span className="block opacity-75">
                  vs {game.opponent}, {game.date}
                </span>
              </div>
            </li>
          ))}
        </ol>
        {games.length > 1 ? (
          <div className="pointer-events-none absolute inset-x-0 top-6 bottom-0" aria-hidden="true">
            <div className="absolute inset-x-0 border-t border-dashed border-ink/60" style={{ bottom: `${(average / max) * 100}%` }} />
          </div>
        ) : null}
      </div>
      <figcaption className="mt-2 flex justify-between gap-3 text-xs text-muted">
        <span>{games[0]?.date}</span>
        {games.length > 1 ? (
          <>
            <span className="flex items-center gap-1.5 text-ink">
              <span className="w-4 border-t border-dashed border-ink/60" aria-hidden="true" />
              {averageLabel} {average}
            </span>
            <span>{games[games.length - 1].date}</span>
          </>
        ) : null}
      </figcaption>
    </figure>
  );
}
