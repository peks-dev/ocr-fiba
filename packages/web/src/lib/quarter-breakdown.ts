export type QuarterKey = "first" | "second" | "third" | "fourth" | "extra";
export type TeamKey = "team_a" | "team_b";

export type QuarterBucket = {
  points: number;
  one_point: number;
  two_point: number;
  three_point: number;
};

export type PointsByQuarter = Record<QuarterKey, QuarterBucket>;

export type QuarterScoringStatus = "complete" | "partial" | "unavailable";

export type QuarterLeader = {
  player_number: string | null;
  name: string | null;
  points: number;
};

export type QuarterScoringSummary = {
  status: QuarterScoringStatus;
  quarters_complete: boolean;
  attributed_points: number;
  unassigned_points: number;
  unassigned_by_quarter: Record<QuarterKey | "unknown_period", number>;
  unassigned_points_by_reason: {
    null_player: number;
    ghost_player: number;
    duplicate_jersey: number;
    unknown_period: number;
  };
  invalid_step_events: number;
  quarter_leaders: Record<QuarterKey, { attributed_points: number; leaders: QuarterLeader[] }> | null;
};

export type SharedPlayerPoints = {
  one_point?: number | null;
  two_point?: number | null;
  three_point?: number | null;
  tree_point?: number | null;
};

export type SharedProgressiveEvent = {
  player_number?: string | number | null;
  running_score?: number | null;
  points?: number | null;
  period?: number | null;
};

export type SharedOcrPlayer = {
  name?: string | null;
  number?: string | number | null;
  points?: SharedPlayerPoints | null;
  points_by_quarter?: PointsByQuarter | null;
};

export type SharedOcrTeam = {
  name?: string | null;
  players?: SharedOcrPlayer[] | null;
  quarter_scoring_summary?: QuarterScoringSummary | null;
};

export type SharedOcrFooter = {
  final_score?: { team_a?: number | null; team_b?: number | null } | null;
  winner?: string | null;
  quarters?: Partial<Record<QuarterKey, { team_a?: number | null; team_b?: number | null } | null>> | null;
} | null;

export type SharedOcrResult = {
  team_a?: SharedOcrTeam | null;
  team_b?: SharedOcrTeam | null;
  progressive_score?: Partial<Record<TeamKey, SharedProgressiveEvent[] | null>> | null;
  footer?: SharedOcrFooter;
};

export type GameFlowQuarter = {
  key: QuarterKey;
  label: string;
  teamAPoints: number | null;
  teamBPoints: number | null;
  teamACumulative: number | null;
  teamBCumulative: number | null;
  leaderA: QuarterLeader[];
  leaderB: QuarterLeader[];
};

export type GameFlowSummary = {
  quarters: GameFlowQuarter[];
  leadChanges: number;
  hasOvertime: boolean;
};

export type RegulationQuarterKey = "first" | "second" | "third" | "fourth";
export const REGULATION_QUARTERS: RegulationQuarterKey[] = ["first", "second", "third", "fourth"];
export const ALL_QUARTERS: QuarterKey[] = ["first", "second", "third", "fourth", "extra"];
const PERIOD_TO_QUARTER: Record<number, QuarterKey> = {
  1: "first",
  2: "second",
  3: "third",
  4: "fourth",
  5: "extra",
};

export const QUARTER_LABELS: Record<QuarterKey, string> = {
  first: "1C",
  second: "2C",
  third: "3C",
  fourth: "4C",
  extra: "EX",
};

export const QUARTER_SHORT_EN: Record<QuarterKey, string> = {
  first: "Q1",
  second: "Q2",
  third: "Q3",
  fourth: "Q4",
  extra: "OT",
};

export function toFiniteInt(value: unknown): number | null {
  if (typeof value === "number" && Number.isFinite(value) && Number.isInteger(value)) {
    return value;
  }
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (/^-?\d+$/.test(trimmed)) return Number(trimmed);
  }
  return null;
}

export function normalizeJerseyNumber(value: unknown): string | null {
  if (value === null || value === undefined || typeof value === "boolean") return null;
  const text = String(value).trim();
  if (!text || text.toLowerCase() === "null") return null;
  return text;
}

export function readPlayerShotCounts(points: SharedPlayerPoints | null | undefined): {
  one: number;
  two: number;
  three: number;
} {
  if (!points) return { one: 0, two: 0, three: 0 };
  const one = toFiniteInt(points.one_point) ?? 0;
  const two = toFiniteInt(points.two_point) ?? 0;
  const three = toFiniteInt(points.three_point ?? points.tree_point) ?? 0;
  return { one, two, three };
}

export function playerTablePointsTotal(player: SharedOcrPlayer): number {
  const { one, two, three } = readPlayerShotCounts(player.points);
  return one + two * 2 + three * 3;
}

export function extractTeamRegulationQuarters(footer: SharedOcrFooter, team: TeamKey): number[] | null {
  const quarters = footer?.quarters;
  if (!quarters) return null;
  const values: number[] = [];
  for (const key of REGULATION_QUARTERS) {
    const val = toFiniteInt(quarters[key]?.[team]);
    if (val === null || val < 0) return null;
    values.push(val);
  }
  return values;
}

function emptyBucket(): QuarterBucket {
  return { points: 0, one_point: 0, two_point: 0, three_point: 0 };
}

export function createEmptyPointsByQuarter(): PointsByQuarter {
  return {
    first: emptyBucket(),
    second: emptyBucket(),
    third: emptyBucket(),
    fourth: emptyBucket(),
    extra: emptyBucket(),
  };
}

function emptyUnassignedByQuarter(): Record<QuarterKey | "unknown_period", number> {
  return {
    first: 0,
    second: 0,
    third: 0,
    fourth: 0,
    extra: 0,
    unknown_period: 0,
  };
}

function emptyUnassignedReasons() {
  return {
    null_player: 0,
    ghost_player: 0,
    duplicate_jersey: 0,
    unknown_period: 0,
  };
}

function expectedTeamTotal(footer: SharedOcrFooter, team: TeamKey, regQuarters: number[] | null): number | null {
  if (!regQuarters) return null;
  const extraVal = toFiniteInt(footer?.quarters?.extra?.[team]);
  const extraPts = extraVal !== null && extraVal >= 0 ? extraVal : 0;
  return regQuarters.reduce((sum, q) => sum + q, 0) + extraPts;
}

export function recomputeTeamProgressiveEvents(
  events: SharedProgressiveEvent[],
  footer: SharedOcrFooter,
  team: TeamKey,
  options: { recomputePoints?: boolean; fillMissingPoints?: boolean; recomputePeriods?: boolean } = {},
): SharedProgressiveEvent[] {
  const { recomputePoints = true, fillMissingPoints = false, recomputePeriods = true } = options;
  const regQuarters = recomputePeriods ? extractTeamRegulationQuarters(footer, team) : null;
  const boundaries: number[] = [];
  if (regQuarters) {
    let cumul = 0;
    for (const q of regQuarters) {
      cumul += q;
      boundaries.push(cumul);
    }
  }

  let prevRunning = 0;
  return events.map((event) => {
    const next = { ...event };
    const rs = toFiniteInt(event.running_score);

    if (rs !== null) {
      const diff = rs - prevRunning;
      if (recomputePoints || (fillMissingPoints && event.points == null)) {
        next.points = diff >= 1 && diff <= 3 ? diff : null;
      }
      prevRunning = rs;
    }

    if (recomputePeriods) {
      if (!regQuarters) {
        next.period = null;
      } else if (rs !== null) {
        let assigned = 5;
        for (let i = 0; i < boundaries.length; i += 1) {
          if (rs <= boundaries[i]) {
            assigned = i + 1;
            break;
          }
        }
        next.period = assigned;
      }
    }

    return next;
  });
}

export function computeTeamQuarterBreakdown(
  teamData: SharedOcrTeam | null | undefined,
  events: SharedProgressiveEvent[],
  footer: SharedOcrFooter,
  team: TeamKey,
): {
  playersByIndex: (PointsByQuarter | null)[];
  summary: QuarterScoringSummary;
} {
  const players = teamData?.players || [];
  const regQuarters = extractTeamRegulationQuarters(footer, team);
  const quartersComplete = regQuarters !== null;
  const expectedTotal = expectedTeamTotal(footer, team, regQuarters);
  const progressiveMissing = Boolean(expectedTotal && expectedTotal > 0 && events.length === 0);

  if (!quartersComplete || progressiveMissing) {
    const unassignedByQuarter = emptyUnassignedByQuarter();
    const reasons = emptyUnassignedReasons();
    let unassignedPoints = 0;
    let invalidStepEvents = 0;

    for (const event of events) {
      const pts = toFiniteInt(event.points);
      if (pts === null || pts < 1 || pts > 3) {
        invalidStepEvents += 1;
        continue;
      }
      const period = toFiniteInt(event.period);
      const qKey = period !== null ? PERIOD_TO_QUARTER[period] : undefined;
      unassignedPoints += pts;
      unassignedByQuarter[qKey || "unknown_period"] += pts;
      reasons.unknown_period += pts;
    }

    return {
      playersByIndex: players.map(() => null),
      summary: {
        status: "unavailable",
        quarters_complete: quartersComplete,
        attributed_points: 0,
        unassigned_points: unassignedPoints,
        unassigned_by_quarter: unassignedByQuarter,
        unassigned_points_by_reason: reasons,
        invalid_step_events: invalidStepEvents,
        quarter_leaders: null,
      },
    };
  }

  const numberToIndices = new Map<string, number[]>();
  players.forEach((player, idx) => {
    const num = normalizeJerseyNumber(player.number);
    if (num !== null) {
      const list = numberToIndices.get(num) || [];
      list.push(idx);
      numberToIndices.set(num, list);
    }
  });

  const duplicateNumbers = new Set<string>();
  const uniqueNumberToIdx = new Map<string, number>();
  for (const [num, indices] of numberToIndices.entries()) {
    if (indices.length > 1) {
      duplicateNumbers.add(num);
    } else {
      uniqueNumberToIdx.set(num, indices[0]);
    }
  }

  const playerBuckets = new Map<number, PointsByQuarter>();
  players.forEach((player, idx) => {
    const num = normalizeJerseyNumber(player.number);
    if (num !== null && !duplicateNumbers.has(num)) {
      playerBuckets.set(idx, createEmptyPointsByQuarter());
    }
  });

  const unassignedByQuarter = emptyUnassignedByQuarter();
  const reasons = emptyUnassignedReasons();
  const attributedByPlayer = new Map<number, number>();
  let attributedPoints = 0;
  let unassignedPoints = 0;
  let invalidStepEvents = 0;

  for (const event of events) {
    const pts = toFiniteInt(event.points);
    if (pts === null || pts < 1 || pts > 3) {
      invalidStepEvents += 1;
      continue;
    }

    const period = toFiniteInt(event.period);
    const qKey = period !== null ? PERIOD_TO_QUARTER[period] : undefined;
    if (!qKey) {
      unassignedPoints += pts;
      unassignedByQuarter.unknown_period += pts;
      reasons.unknown_period += pts;
      continue;
    }

    const pn = normalizeJerseyNumber(event.player_number);
    if (pn === null) {
      unassignedPoints += pts;
      unassignedByQuarter[qKey] += pts;
      reasons.null_player += pts;
      continue;
    }

    if (duplicateNumbers.has(pn)) {
      unassignedPoints += pts;
      unassignedByQuarter[qKey] += pts;
      reasons.duplicate_jersey += pts;
      continue;
    }

    const playerIdx = uniqueNumberToIdx.get(pn);
    if (playerIdx === undefined) {
      unassignedPoints += pts;
      unassignedByQuarter[qKey] += pts;
      reasons.ghost_player += pts;
      continue;
    }

    const bucket = playerBuckets.get(playerIdx)![qKey];
    bucket.points += pts;
    if (pts === 1) bucket.one_point += 1;
    else if (pts === 2) bucket.two_point += 1;
    else bucket.three_point += 1;
    attributedPoints += pts;
    attributedByPlayer.set(playerIdx, (attributedByPlayer.get(playerIdx) || 0) + pts);
  }

  let allTableTotalsMatch = true;
  const playersByIndex: (PointsByQuarter | null)[] = players.map((player, idx) => {
    const bucket = playerBuckets.get(idx);
    if (bucket) {
      if (playerTablePointsTotal(player) !== (attributedByPlayer.get(idx) || 0)) {
        allTableTotalsMatch = false;
      }
      return bucket;
    }
    if (playerTablePointsTotal(player) > 0) {
      allTableTotalsMatch = false;
    }
    return null;
  });

  const quarterLeaders = {} as NonNullable<QuarterScoringSummary["quarter_leaders"]>;
  for (const qKey of ALL_QUARTERS) {
    const scorers: { idx: number; points: number }[] = [];
    for (let idx = 0; idx < players.length; idx += 1) {
      const bucket = playerBuckets.get(idx);
      if (!bucket) continue;
      const pts = bucket[qKey].points;
      if (pts > 0) scorers.push({ idx, points: pts });
    }
    const quarterAttributed = scorers.reduce((sum, s) => sum + s.points, 0);
    const maxPts = scorers.reduce((max, s) => Math.max(max, s.points), 0);
    const leaders: QuarterLeader[] = scorers
      .filter((s) => s.points === maxPts)
      .map((s) => ({
        player_number: normalizeJerseyNumber(players[s.idx].number),
        name: players[s.idx].name ?? null,
        points: s.points,
      }));
    quarterLeaders[qKey] = { attributed_points: quarterAttributed, leaders };
  }

  const isComplete =
    unassignedPoints === 0 &&
    invalidStepEvents === 0 &&
    duplicateNumbers.size === 0 &&
    expectedTotal !== null &&
    attributedPoints === expectedTotal &&
    allTableTotalsMatch;

  return {
    playersByIndex,
    summary: {
      status: isComplete ? "complete" : "partial",
      quarters_complete: true,
      attributed_points: attributedPoints,
      unassigned_points: unassignedPoints,
      unassigned_by_quarter: unassignedByQuarter,
      unassigned_points_by_reason: reasons,
      invalid_step_events: invalidStepEvents,
      quarter_leaders: quarterLeaders,
    },
  };
}

export function recomputeResultQuarterScoring<T extends SharedOcrResult>(
  result: T,
  options: {
    recomputePoints?: boolean;
    fillMissingPoints?: boolean;
    recomputePeriods?: boolean;
    teams?: TeamKey[];
  } = {},
): T {
  const {
    recomputePoints = false,
    fillMissingPoints = false,
    recomputePeriods = false,
    teams = ["team_a", "team_b"],
  } = options;
  const footer = result.footer || null;
  const progressive = { ...(result.progressive_score || {}) };
  const nextResult: T = { ...result };

  for (const team of teams) {
    const rawEvents = progressive[team] || [];
    const nextEvents =
      recomputePoints || fillMissingPoints || recomputePeriods
        ? recomputeTeamProgressiveEvents(rawEvents, footer, team, {
            recomputePoints,
            fillMissingPoints,
            recomputePeriods,
          })
        : rawEvents;
    progressive[team] = nextEvents;

    const currentTeam = result[team];
    const { playersByIndex, summary } = computeTeamQuarterBreakdown(currentTeam, nextEvents, footer, team);
    const nextPlayers = (currentTeam?.players || []).map((player, idx) => ({
      ...player,
      points_by_quarter: playersByIndex[idx] ?? null,
    }));

    nextResult[team] = {
      ...(currentTeam || {}),
      players: nextPlayers,
      quarter_scoring_summary: summary,
    } as T[typeof team];
  }

  nextResult.progressive_score = progressive as T["progressive_score"];
  return nextResult;
}

export function resolveTeamQuarterBreakdown(
  result: SharedOcrResult | null | undefined,
  team: TeamKey,
): {
  playersByIndex: (PointsByQuarter | null)[];
  summary: QuarterScoringSummary;
} {
  const teamData = result?.[team];
  const players = teamData?.players || [];
  const hasStoredBreakdown =
    Boolean(teamData?.quarter_scoring_summary) &&
    players.every((player) => "points_by_quarter" in player);

  if (hasStoredBreakdown && teamData?.quarter_scoring_summary) {
    return {
      playersByIndex: players.map((player) => player.points_by_quarter ?? null),
      summary: teamData.quarter_scoring_summary,
    };
  }

  const rawEvents = result?.progressive_score?.[team] || [];
  const footer = result?.footer || null;
  const needsEvents = rawEvents.some((e) => e.points == null || e.period == null);
  const events = needsEvents
    ? recomputeTeamProgressiveEvents(rawEvents, footer, team, {
        recomputePoints: rawEvents.some((e) => e.points == null),
        recomputePeriods: rawEvents.some((e) => e.period == null),
      })
    : rawEvents;

  return computeTeamQuarterBreakdown(teamData, events, footer, team);
}

export function buildGameFlowSummary(result: SharedOcrResult | null | undefined): GameFlowSummary {
  const summaryA = resolveTeamQuarterBreakdown(result, "team_a").summary;
  const summaryB = resolveTeamQuarterBreakdown(result, "team_b").summary;
  const quarters = result?.footer?.quarters;

  const extraA = toFiniteInt(quarters?.extra?.team_a);
  const extraB = toFiniteInt(quarters?.extra?.team_b);
  const hasOvertime =
    (extraA !== null && extraA > 0) ||
    (extraB !== null && extraB > 0) ||
    Boolean(summaryA.quarter_leaders?.extra?.leaders.length) ||
    Boolean(summaryB.quarter_leaders?.extra?.leaders.length);

  const activeKeys: QuarterKey[] = hasOvertime ? ALL_QUARTERS : REGULATION_QUARTERS;

  let cumulA: number | null = 0;
  let cumulB: number | null = 0;
  let prevLeader: "a" | "b" | "tie" | null = null;
  let leadChanges = 0;

  const flowQuarters: GameFlowQuarter[] = activeKeys.map((key) => {
    const qa = toFiniteInt(quarters?.[key]?.team_a);
    const qb = toFiniteInt(quarters?.[key]?.team_b);
    cumulA = cumulA !== null && qa !== null ? cumulA + qa : key === "extra" && qa === null ? cumulA : null;
    cumulB = cumulB !== null && qb !== null ? cumulB + qb : key === "extra" && qb === null ? cumulB : null;

    if (cumulA !== null && cumulB !== null && cumulA !== cumulB) {
      const currentLeader = cumulA > cumulB ? "a" : "b";
      if (prevLeader && prevLeader !== "tie" && prevLeader !== currentLeader) {
        leadChanges += 1;
      }
      prevLeader = currentLeader;
    }

    return {
      key,
      label: QUARTER_LABELS[key],
      teamAPoints: qa,
      teamBPoints: qb,
      teamACumulative: cumulA,
      teamBCumulative: cumulB,
      leaderA: summaryA.quarter_leaders?.[key]?.leaders || [],
      leaderB: summaryB.quarter_leaders?.[key]?.leaders || [],
    };
  });

  return {
    quarters: flowQuarters,
    leadChanges,
    hasOvertime,
  };
}

export function sumPlayerQuarterPoints(pointsByQuarter: PointsByQuarter | null | undefined): number {
  if (!pointsByQuarter) return 0;
  return ALL_QUARTERS.reduce((sum, key) => sum + (pointsByQuarter[key]?.points || 0), 0);
}
