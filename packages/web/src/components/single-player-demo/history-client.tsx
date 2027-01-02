"use client";

import { useEffect, useRef, useState } from "react";
import { ClipboardList, Trash2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { EmptyState } from "@/components/ui/empty-state";
import { LocalTime } from "@/components/ui/local-time";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { ResultBadge } from "@/components/ui/stats";
import { cn } from "@/lib/cn";

import { readSavedGames, writeSavedGames } from "./storage";
import { sortMostRecentFirst } from "./stats-utils";
import type { SavedSinglePlayerGame } from "./types";
import { GameDetail } from "./ui";

const DEFAULT_BASE_PATH = "/test/player";

export function HistoryClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const [games, setGames] = useState<SavedSinglePlayerGame[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [isBooting, setIsBooting] = useState(true);
  const detailRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    setGames(sortMostRecentFirst(readSavedGames()));
    setIsBooting(false);
  }, []);

  const selectedGame = games.find((game) => game.id === selectedId) || games[0] || null;

  function selectGame(id: string) {
    setSelectedId(id);
    // Below lg the detail sits under the list, out of view.
    if (!window.matchMedia("(min-width: 64rem)").matches) {
      requestAnimationFrame(() => detailRef.current?.scrollIntoView({ block: "start" }));
    }
  }

  function persist(next: SavedSinglePlayerGame[]) {
    writeSavedGames(next);
    setGames(next);
  }

  function deleteGame(game: SavedSinglePlayerGame) {
    persist(games.filter((item) => item.id !== game.id));
    setSelectedId(null);
    toast.success(`Game vs ${game.opponent} deleted.`, {
      action: {
        label: "Undo",
        onClick: () => persist(sortMostRecentFirst([game, ...readSavedGames().filter((item) => item.id !== game.id)])),
      },
    });
  }

  function clearHistory() {
    persist([]);
    setSelectedId(null);
    toast.success("All games deleted.");
  }

  if (isBooting) return <PanelSkeleton label="Loading your games" />;

  if (!selectedGame) {
    return (
      <EmptyState
        icon={ClipboardList}
        title="No saved games yet"
        description="Capture a scoresheet and save your stats to review them here."
        ctaHref={`${basePath}/capture`}
        ctaLabel="Capture a game"
      />
    );
  }

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
      <Card>
        <CardHeader
          className="p-5 pb-4 sm:px-6"
          title={`${games.length} ${games.length === 1 ? "game" : "games"}`}
          description="Saved in this browser only."
          action={
            <ConfirmDialog
              trigger={
                <Button variant="danger-ghost" size="sm">
                  Delete all
                </Button>
              }
              title={`Delete all ${games.length} games?`}
              description="They are stored only in this browser, so there is no copy to recover."
              confirmLabel="Delete all games"
              onConfirm={clearHistory}
            />
          }
        />
        <ul className="divide-y divide-border border-t border-border lg:max-h-[38rem] lg:overflow-y-auto">
          {games.map((game) => {
            const active = game.id === selectedGame.id;
            return (
              <li key={game.id}>
                <button
                  type="button"
                  aria-pressed={active}
                  onClick={() => selectGame(game.id)}
                  className={cn("flex w-full items-center gap-4 px-5 py-3.5 text-left transition-colors sm:px-6", active ? "bg-primary/10" : "hover:bg-elevated")}
                >
                  <span className="w-10 shrink-0 text-center">
                    <span className="font-score block text-2xl leading-none text-ink">{game.player.totalPoints}</span>
                    <span className="text-xs text-muted">pts</span>
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-semibold text-ink">vs {game.opponent}</span>
                    <span className="block truncate text-sm text-muted">
                      {game.finalScore}, {game.gameDate}
                    </span>
                  </span>
                  <ResultBadge label={game.resultLabel} />
                </button>
              </li>
            );
          })}
        </ul>
      </Card>

      <Card ref={detailRef} className="scroll-mt-20 p-5 sm:p-6">
        <GameDetail
          game={selectedGame}
          footer={
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
              <p className="text-sm text-muted">
                Saved <LocalTime value={selectedGame.savedAt} />
              </p>
              <Button variant="danger-ghost" size="sm" onClick={() => deleteGame(selectedGame)}>
                <Trash2 aria-hidden="true" />
                Delete game
              </Button>
            </div>
          }
        />
      </Card>
    </div>
  );
}
