import type {
  PointsByQuarter,
  QuarterKey,
  QuarterScoringSummary,
  SharedProgressiveEvent,
} from "../../lib/quarter-breakdown";

export type TeamKey = "team_a" | "team_b";
export type RunStatus = "queued" | "pending" | "running" | "completed" | "failed" | "cancelled" | "skipped" | string;

export type PlayerPoints = {
  one_point?: number | null;
  two_point?: number | null;
  tree_point?: number | null;
  three_point?: number | null;
};

export type OcrPlayer = {
  name?: string | null;
  number?: string | number | null;
  points?: PlayerPoints | null;
  points_by_quarter?: PointsByQuarter | null;
  fouls?: unknown[] | null;
  entered?: boolean | null;
  started?: boolean | null;
};

export type OcrTeam = {
  name?: string | null;
  captain?: string | null;
  players?: OcrPlayer[] | null;
  quarter_scoring_summary?: QuarterScoringSummary | null;
};

export type OcrResult = {
  header?: {
    league?: string | null;
    tournament?: string | null;
    date?: string | null;
    time?: string | null;
  } | null;
  team_a?: OcrTeam | null;
  team_b?: OcrTeam | null;
  progressive_score?: {
    team_a?: SharedProgressiveEvent[] | null;
    team_b?: SharedProgressiveEvent[] | null;
  } | null;
  footer?: {
    final_score?: { team_a?: number | null; team_b?: number | null } | null;
    winner?: string | null;
    quarters?: Partial<Record<QuarterKey, { team_a?: number | null; team_b?: number | null } | null>> | null;
  } | null;
  validation_warnings?: unknown[] | null;
};

export type ClubPlayer = {
  id: string;
  name: string;
  number: string;
  position?: string;
  createdAt: string;
};

export type ClubGamePlayerStat = {
  playerId?: string;
  playerName: string;
  number: string;
  onePoint: number;
  twoPoint: number;
  threePoint: number;
  totalPoints: number;
  foulsCount: number;
  started: boolean;
  entered: boolean;
  matchedRoster: boolean;
  pointsByQuarter?: PointsByQuarter | null;
};

export type ClubGameQuarterScore = {
  club: number | null;
  opponent: number | null;
};

export type ClubGame = {
  id: string;
  runId: string;
  savedAt: string;
  gameDate: string;
  tournament: string;
  clubTeamName: string;
  opponent: string;
  finalScore: string;
  resultLabel: "Win" | "Loss" | "Result pending";
  stats: ClubGamePlayerStat[];
  quarterScores?: Partial<Record<QuarterKey, ClubGameQuarterScore>>;
};

export type ClubStore = {
  clubName: string;
  roster: ClubPlayer[];
  games: ClubGame[];
};
