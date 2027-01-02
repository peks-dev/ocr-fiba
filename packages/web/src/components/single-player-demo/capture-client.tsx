"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { Search, UserRound } from "lucide-react";

import { CapturePanel } from "@/components/capture/capture-panel";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Input } from "@/components/ui/input";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Jersey } from "@/components/ui/stats";
import { cn } from "@/lib/cn";
import { useOcrRunCapture } from "@/lib/use-ocr-run-capture";

import { createSavedGame, extractPlayers, formatFinalScore, formatGameTitle } from "./result-utils";
import { readSavedGames, writeSavedGames } from "./storage";
import type { OcrResult } from "./types";
import { GameDetail } from "./ui";

export function CaptureClient() {
  const [selectedPlayerId, setSelectedPlayerId] = useState<string | null>(null);
  const [savedPlayerId, setSavedPlayerId] = useState<string | null>(null);
  const [query, setQuery] = useState("");

  const capture = useOcrRunCapture<OcrResult>({
    onResultLoaded: () => {
      setSelectedPlayerId(null);
      setSavedPlayerId(null);
      setQuery("");
    },
  });
  const { isBooting, result, run, startOcr } = capture;

  const players = useMemo(() => extractPlayers(result), [result]);
  const visiblePlayers = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return needle ? players.filter((player) => player.name.toLowerCase().includes(needle) || player.number === needle) : players;
  }, [players, query]);
  const selectedPlayer = players.find((player) => player.id === selectedPlayerId) || null;
  const pendingGame = useMemo(
    () => (result && run?.run_id && selectedPlayer ? createSavedGame(result, run.run_id, selectedPlayer) : null),
    [result, run?.run_id, selectedPlayer],
  );

  function saveSelectedGame() {
    if (!pendingGame) return;
    const current = readSavedGames();
    const next = [
      pendingGame,
      ...current.filter((game) => game.runId !== pendingGame.runId || game.player.id !== pendingGame.player.id),
    ].slice(0, 30);
    writeSavedGames(next);
    setSavedPlayerId(pendingGame.player.id);
  }

  if (isBooting) return <PanelSkeleton label="Loading capture" />;

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
      <CapturePanel
        capture={capture}
        title="Scoresheet"
        description="One clear photo of the full sheet is enough."
        onStart={() => void startOcr()}
      />

      <Card className="p-5 sm:p-6">
        {players.length === 0 ? (
          <>
            <CardHeader title="Your game" />
            <div className="mt-5">
              <EmptyState
                icon={UserRound}
                title={result ? "No players were found on this sheet" : "Your stats will show up here"}
                description={result ? "Try another photo with the player lists in focus." : "After the sheet is read, pick your name to see your points and fouls."}
              />
            </div>
          </>
        ) : (
          <>
            <CardHeader
              title={formatGameTitle(result)}
              description={`Final score ${formatFinalScore(result)}`}
              action={
                result?.validation_warnings?.length ? (
                  <Badge tone="warning">
                    {result.validation_warnings.length} {result.validation_warnings.length === 1 ? "reading to check" : "readings to check"}
                  </Badge>
                ) : null
              }
            />

            <div className="relative mt-5">
              <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-faint" aria-hidden="true" />
              <Input value={query} onChange={(event) => setQuery(event.target.value)} type="search" placeholder="Find your name or number" aria-label="Find your name or number" className="pl-9" />
            </div>
            <ul className="mt-2 max-h-72 divide-y divide-border overflow-y-auto rounded-card border border-border">
              {visiblePlayers.map((player) => {
                const active = player.id === selectedPlayerId;
                return (
                  <li key={player.id}>
                    <button
                      type="button"
                      aria-pressed={active}
                      onClick={() => setSelectedPlayerId(player.id)}
                      className={cn("flex w-full items-center gap-3 px-3 py-2 text-left transition-colors", active ? "bg-primary/10" : "hover:bg-elevated")}
                    >
                      <Jersey number={player.number} active={active} />
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-sm font-semibold text-ink">{player.name}</span>
                        <span className="block truncate text-sm text-muted">{player.teamName}</span>
                      </span>
                      <span className="text-sm text-muted">
                        <span className="font-score text-lg text-ink">{player.totalPoints}</span> pts
                      </span>
                    </button>
                  </li>
                );
              })}
              {visiblePlayers.length === 0 ? <li className="px-4 py-6 text-center text-sm text-muted">No player matches “{query}”.</li> : null}
            </ul>

            {pendingGame ? (
              <div className="mt-6">
                <GameDetail
                  game={pendingGame}
                  footer={
                    savedPlayerId === pendingGame.player.id ? (
                      <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-card bg-success-soft p-3.5">
                        <p className="text-sm font-semibold text-success">Saved to your history.</p>
                        <Link href="/test/player/progress" className={buttonVariants({ size: "sm", variant: "secondary" })}>
                          See progress
                        </Link>
                      </div>
                    ) : (
                      <Button size="lg" className="w-full" onClick={saveSelectedGame}>
                        Save game
                      </Button>
                    )
                  }
                />
              </div>
            ) : (
              <p className="mt-4 text-sm text-muted">Pick your name to see your game.</p>
            )}
          </>
        )}
      </Card>
    </div>
  );
}
