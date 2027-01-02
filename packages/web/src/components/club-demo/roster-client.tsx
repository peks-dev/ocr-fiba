"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { Pencil, Trash2, Users } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Field, Input } from "@/components/ui/input";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { Jersey } from "@/components/ui/stats";

import { deleteRosterPlayer, readClubStore, upsertRosterPlayer, writeClubStore } from "./storage";
import type { ClubPlayer, ClubStore } from "./types";

const INITIAL_STORE: ClubStore = { clubName: "My Club", roster: [], games: [] };

export function RosterClient() {
  const [store, setStore] = useState<ClubStore>(INITIAL_STORE);
  const [clubName, setClubName] = useState(INITIAL_STORE.clubName);
  const [name, setName] = useState("");
  const [number, setNumber] = useState("");
  const [position, setPosition] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState("");
  const [editNumber, setEditNumber] = useState("");
  const [isBooting, setIsBooting] = useState(true);

  useEffect(() => {
    const saved = readClubStore();
    setStore(saved);
    setClubName(saved.clubName);
    setIsBooting(false);
  }, []);

  const sortedRoster = useMemo(
    () => [...store.roster].sort((a, b) => a.name.localeCompare(b.name) || Number(a.number) - Number(b.number)),
    [store.roster],
  );

  function persist(next: ClubStore) {
    setStore(next);
    writeClubStore(next);
  }

  function saveClubName(value: string) {
    const nextName = value.trim() || "My Club";
    setClubName(nextName);
    if (nextName !== store.clubName) persist({ ...store, clubName: nextName });
  }

  function addPlayer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleanName = name.trim();
    const cleanNumber = number.trim().replace(/^0+(?=\d)/, "");
    if (!cleanName || !cleanNumber) {
      toast.error("Add player name and jersey number.");
      return;
    }
    const duplicate = store.roster.some((player) => player.name.trim().toLowerCase() === cleanName.toLowerCase());
    if (duplicate) {
      toast.error(`${cleanName} is already in your roster.`);
      return;
    }
    const player: ClubPlayer = {
      id: `player:${cleanNumber}:${Date.now()}`,
      name: cleanName,
      number: cleanNumber,
      position: position.trim() || undefined,
      createdAt: new Date().toISOString(),
    };
    persist(upsertRosterPlayer(store, player));
    setName("");
    setNumber("");
    setPosition("");
    toast.success(`${cleanName} added.`);
  }

  function startEditing(player: ClubPlayer) {
    setEditingId(player.id);
    setEditName(player.name);
    setEditNumber(player.number);
  }

  function saveEdit(player: ClubPlayer) {
    const cleanName = editName.trim();
    const cleanNumber = editNumber.trim().replace(/^0+(?=\d)/, "");
    if (!cleanName) {
      toast.error("Player name is required.");
      return;
    }
    const nextPlayer = { ...player, name: cleanName, number: cleanNumber || player.number };
    persist(upsertRosterPlayer(store, nextPlayer));
    setEditingId(null);
    toast.success(`${cleanName} updated.`);
  }

  function removePlayer(player: ClubPlayer) {
    persist(deleteRosterPlayer(store, player.id));
    toast.success(`${player.name} removed.`, {
      action: {
        label: "Undo",
        onClick: () => persist(upsertRosterPlayer(readClubStore(), player)),
      },
    });
  }

  if (isBooting) return <PanelSkeleton label="Loading the roster" />;

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)]">
      <Card>
        <CardHeader
          className="p-5 pb-4 sm:px-6"
          title={`${sortedRoster.length} ${sortedRoster.length === 1 ? "player" : "players"}`}
          description="Scoresheets are matched to players by name, so keep the spelling you want to see in every report."
        />
        {sortedRoster.length === 0 ? (
          <div className="px-5 pb-5 sm:px-6 sm:pb-6">
            <EmptyState
              icon={Users}
              title="No players yet"
              description="Capture a scoresheet and choose your team. Its players are added here."
              ctaHref="/test/club/capture"
              ctaLabel="Capture a game"
            />
          </div>
        ) : (
          <ul className="divide-y divide-border border-t border-border">
            {sortedRoster.map((player) =>
              editingId === player.id ? (
                <li key={player.id} className="bg-elevated px-5 py-4 sm:px-6">
                  <form
                    className="grid grid-cols-[4.5rem_minmax(0,1fr)] items-end gap-3 sm:grid-cols-[4.5rem_minmax(0,1fr)_auto]"
                    onSubmit={(event) => {
                      event.preventDefault();
                      saveEdit(player);
                    }}
                    onKeyDown={(event) => {
                      if (event.key === "Escape") setEditingId(null);
                    }}
                  >
                    <Field label="Number">
                      <Input value={editNumber} onChange={(event) => setEditNumber(event.target.value)} inputMode="numeric" />
                    </Field>
                    <Field label="Name">
                      <Input value={editName} onChange={(event) => setEditName(event.target.value)} autoFocus />
                    </Field>
                    <div className="col-span-2 flex gap-2 sm:col-span-1">
                      <Button type="submit">Save</Button>
                      <Button variant="ghost" onClick={() => setEditingId(null)}>
                        Cancel
                      </Button>
                    </div>
                  </form>
                </li>
              ) : (
                <li key={player.id} className="flex items-center gap-3 py-2 pr-3 pl-5 sm:pr-4 sm:pl-6">
                  <Jersey number={player.number || "–"} />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-semibold text-ink">{player.name}</p>
                    {player.position ? <p className="truncate text-sm text-muted">{player.position}</p> : null}
                  </div>
                  <Button variant="ghost" size="icon" onClick={() => startEditing(player)} aria-label={`Edit ${player.name}`}>
                    <Pencil aria-hidden="true" />
                  </Button>
                  <Button variant="danger-ghost" size="icon" onClick={() => removePlayer(player)} aria-label={`Remove ${player.name}`}>
                    <Trash2 aria-hidden="true" />
                  </Button>
                </li>
              ),
            )}
          </ul>
        )}
      </Card>

      <div className="space-y-6">
        <Card className="p-5 sm:p-6">
          <Field label="Club name">
            <Input value={clubName} onChange={(event) => setClubName(event.target.value)} onBlur={() => saveClubName(clubName)} placeholder="My Club" />
          </Field>
        </Card>
        <Card className="p-5 sm:p-6">
          <CardHeader title="Add a player" description="For players who have not been on a scoresheet yet." />
          <form onSubmit={addPlayer} className="mt-5 space-y-4">
            <div className="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-3">
              <Field label="Number">
                <Input value={number} onChange={(event) => setNumber(event.target.value)} inputMode="numeric" required />
              </Field>
              <Field label="Name">
                <Input value={name} onChange={(event) => setName(event.target.value)} required />
              </Field>
            </div>
            <Field label="Position (optional)">
              <Input value={position} onChange={(event) => setPosition(event.target.value)} placeholder="Guard" />
            </Field>
            <Button type="submit" variant="secondary" className="w-full">
              Add player
            </Button>
          </form>
        </Card>
      </div>
    </div>
  );
}
