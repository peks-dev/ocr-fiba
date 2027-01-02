import { Fragment } from "react";

import { cn } from "@/lib/cn";

// Illustration for the login page: a fragment of a FIBA running-score column
// and the per-quarter totals it turns into. Both come from the same events, so
// the "extracted" numbers always match the marks on the paper.
type Basket = [jersey: number, points: 1 | 2 | 3, quarter: 1 | 2];

const TEAM_A: Basket[] = [[7, 2, 1], [5, 3, 1], [7, 2, 1], [11, 1, 1], [11, 1, 1], [4, 2, 1], [15, 3, 2], [7, 2, 2], [4, 2, 2], [9, 1, 2]];
const TEAM_B: Basket[] = [[8, 2, 1], [8, 2, 1], [14, 3, 1], [6, 1, 1], [12, 2, 1], [17, 2, 2], [14, 3, 2], [8, 1, 2], [6, 2, 2]];
const ROWS = 20;

type Mark = { jersey: number; points: number; quarter: number; closes: boolean };

function marksByScore(baskets: Basket[]) {
  const marks = new Map<number, Mark>();
  let score = 0;
  baskets.forEach(([jersey, points, quarter], index) => {
    score += points;
    marks.set(score, { jersey, points, quarter, closes: baskets[index + 1]?.[2] !== quarter });
  });
  return marks;
}

function quarterTotal(baskets: Basket[], quarter: number) {
  return baskets.reduce((sum, basket) => (basket[2] === quarter ? sum + basket[1] : sum), 0);
}

export function RunningScoreArt() {
  const a = marksByScore(TEAM_A);
  const b = marksByScore(TEAM_B);
  return (
    <div aria-hidden="true" className="flex items-end gap-8 xl:gap-12">
      <div className="grid grid-cols-4 border-t border-l border-ink/70 bg-surface">
        {["A", "B"].map((team) => (
          <div key={team} className="col-span-2 border-r border-b border-ink/70 py-1 text-center text-sm font-semibold text-ink">
            {team}
          </div>
        ))}
        {Array.from({ length: ROWS }, (_, index) => index + 1).map((score) => (
          <Fragment key={score}>
            <JerseyCell mark={a.get(score)} />
            <ScoreCell score={score} mark={a.get(score)} />
            <ScoreCell score={score} mark={b.get(score)} />
            <JerseyCell mark={b.get(score)} />
          </Fragment>
        ))}
      </div>

      <table className="mb-2 w-44 border-collapse text-right text-ink">
        <thead>
          <tr className="border-b border-ink/70 text-sm">
            <th className="py-2" />
            <th className="py-2 font-semibold">A</th>
            <th className="py-2 font-semibold">B</th>
          </tr>
        </thead>
        <tbody className="font-score text-2xl">
          {[1, 2].map((quarter) => (
            <tr key={quarter} className="border-b border-border">
              <td className={cn("py-2 text-left", penText(quarter))}>Q{quarter}</td>
              <td>{quarterTotal(TEAM_A, quarter)}</td>
              <td>{quarterTotal(TEAM_B, quarter)}</td>
            </tr>
          ))}
          <tr>
            <td className="py-2 text-left font-sans text-sm font-medium text-muted">Half</td>
            <td>{quarterTotal(TEAM_A, 1) + quarterTotal(TEAM_A, 2)}</td>
            <td>{quarterTotal(TEAM_B, 1) + quarterTotal(TEAM_B, 2)}</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}

function penText(quarter: number) {
  return quarter % 2 === 1 ? "text-pen-odd" : "text-pen-even";
}

const cell = "font-score relative grid h-6 w-11 place-items-center border-r border-ink/25 text-sm xl:h-7 xl:w-13 xl:text-base";

function JerseyCell({ mark }: { mark?: Mark }) {
  return (
    <div className={cn(cell, "border-b", mark?.closes ? "border-b-2 border-b-current" : "border-b-ink/25", mark && penText(mark.quarter))}>
      {mark ? <span className={cn("grid size-5 place-items-center leading-none xl:size-6", mark.points === 3 && "rounded-full border-[1.5px] border-current")}>{mark.jersey}</span> : null}
    </div>
  );
}

function ScoreCell({ score, mark }: { score: number; mark?: Mark }) {
  return (
    <div className={cn(cell, "border-b bg-background/60", mark?.closes ? "border-b-2 border-b-current" : "border-b-ink/25", mark && penText(mark.quarter))}>
      <span className="text-ink">{score}</span>
      {mark ? (
        <svg viewBox="0 0 44 24" className="absolute inset-0 size-full overflow-visible" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
          {mark.points === 1 ? <circle cx="22" cy="12" r="6.5" fill="currentColor" stroke="none" opacity="0.75" /> : <path d="M12 20 32 4" />}
          {mark.closes ? <circle cx="22" cy="12" r="10.5" /> : null}
        </svg>
      ) : null}
    </div>
  );
}
