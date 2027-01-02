"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ClipboardList } from "lucide-react";
import { toast } from "sonner";

import { CapturePanel } from "@/components/capture/capture-panel";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Jersey } from "@/components/ui/stats";
import { cn } from "@/lib/cn";
import { useOcrRunCapture } from "@/lib/use-ocr-run-capture";

import { createGameFromResult, teamName } from "./result-utils";
import { addClubGame, addDetectedPlayersToRoster, readClubStore, writeClubStore } from "./storage";
import type { ClubStore, OcrResult, TeamKey } from "./types";

const INITIAL_STORE: ClubStore = { clubName: "My Club", roster: [], games: [] };

export function CaptureClient() {
  const [store, setStore] = useState<ClubStore>(INITIAL_STORE);
  const [selectedTeam, setSelectedTeam] = useState<TeamKey>("team_a");
  const [savedKey, setSavedKey] = useState<string | null>(null);

  const capture = useOcrRunCapture<OcrResult>({
    onResultLoaded: () => {
      setSelectedTeam("team_a");
      setSavedKey(null);
    },
  });
  const { isBooting, run, result, startOcr } = capture;

  useEffect(() => {
    setStore(readClubStore());
  }, []);

  const previewGame = result && run?.run_id ? createGameFromResult(result, run.run_id, selectedTeam, store.roster) : null;
  const newPlayers = previewGame ? previewGame.stats.filter((stat) => !stat.matchedRoster).length : 0;
  const isSaved = Boolean(run?.run_id) && savedKey === `${run?.run_id}:${selectedTeam}`;

  function saveGame() {
    if (!previewGame || !result || !run?.run_id) return;
    const rosterUpdate = addDetectedPlayersToRoster(store, previewGame.stats);
    const finalGame = createGameFromResult(result, run.run_id, selectedTeam, rosterUpdate.store.roster);
    const next = addClubGame(rosterUpdate.store, finalGame);
    setStore(next);
    writeClubStore(next);
    setSavedKey(`${run.run_id}:${selectedTeam}`);
    toast.success(
      rosterUpdate.addedCount > 0
        ? `Game saved. ${rosterUpdate.addedCount} ${rosterUpdate.addedCount === 1 ? "player" : "players"} added to the roster.`
        : "Game saved.",
    );
  }

  if (isBooting) return <PanelSkeleton label="Loading capture" />;

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
      <CapturePanel
        capture={capture}
        title="Scoresheet"
        description="Your roster is built from the player names on the sheet."
        onStart={() => void startOcr()}
      />

      <Card className="p-5 sm:p-6">
        {!result || !previewGame ? (
          <>
            <CardHeader title="Game preview" />
            <div className="mt-5">
              <EmptyState icon={ClipboardList} title="Both teams will show up here" description="After the sheet is read, choose which side is your club and save the game." />
            </div>
          </>
        ) : (
          <>
            <CardHeader title="Which team is yours?" description={`${previewGame.tournament}, ${previewGame.gameDate}`} />
            <div role="group" aria-label="Your team" className="mt-4 grid grid-cols-2 gap-3">
              {(["team_a", "team_b"] as TeamKey[]).map((team) => {
                const active = selectedTeam === team;
                return (
                  <button
                    key={team}
                    type="button"
                    aria-pressed={active}
                    onClick={() => setSelectedTeam(team)}
                    className={cn(
                      "min-w-0 rounded-card border p-3.5 text-left transition-colors",
                      active ? "border-primary bg-primary/10 ring-1 ring-primary" : "border-border hover:border-faint hover:bg-elevated",
                    )}
                  >
                    <span className="flex items-start justify-between gap-2">
                      <span className="min-w-0 text-sm font-semibold [overflow-wrap:anywhere] text-ink">{teamName(result, team)}</span>
                      <span className="font-score text-2xl leading-none text-ink">{result.footer?.final_score?.[team] ?? "–"}</span>
                    </span>
                    <span className="mt-1 block text-sm text-muted">{result[team]?.players?.length || 0} players</span>
                  </button>
                );
              })}
            </div>

            <div className="mt-6 flex items-center justify-between gap-3">
              <h3 className="text-sm font-semibold text-ink">{previewGame.clubTeamName} players</h3>
              {newPlayers > 0 ? <Badge tone="primary">{newPlayers} new to your roster</Badge> : <Badge tone="success">All in your roster</Badge>}
            </div>
            <ul className="mt-2 max-h-96 divide-y divide-border overflow-y-auto rounded-card border border-border">
              {previewGame.stats.map((stat) => (
                <li key={`${stat.number}:${stat.playerName}`} className="flex items-center gap-3 px-3 py-2">
                  <Jersey number={stat.number} />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-semibold text-ink">{stat.playerName}</span>
                    <span className="block text-sm text-muted">
                      {stat.foulsCount} {stat.foulsCount === 1 ? "foul" : "fouls"}
                      {stat.matchedRoster ? "" : ", new"}
                    </span>
                  </span>
                  <span className="text-sm text-muted">
                    <span className="font-score text-lg text-ink">{stat.totalPoints}</span> pts
                  </span>
                </li>
              ))}
            </ul>

            {isSaved ? (
              <div role="status" className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-card bg-success-soft p-3.5">
                <p className="text-sm font-semibold text-success">Saved to {previewGame.clubTeamName}.</p>
                <Link href="/test/club/overview" className={buttonVariants({ size: "sm", variant: "secondary" })}>
                  See overview
                </Link>
              </div>
            ) : (
              <Button size="lg" onClick={saveGame} className="mt-5 w-full">
                Save game{newPlayers > 0 ? ` and add ${newPlayers} ${newPlayers === 1 ? "player" : "players"}` : ""}
              </Button>
            )}
          </>
        )}
      </Card>
    </div>
  );
}
