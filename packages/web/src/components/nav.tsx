"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { CircleUser, LogOut, Menu, Monitor, Moon, Sun, X } from "lucide-react";
import { useTheme } from "next-themes";
import { Dialog, DropdownMenu } from "radix-ui";
import { toast } from "sonner";

import { Brand } from "@/components/brand";
import { buttonVariants } from "@/components/ui/button";
import { Segmented } from "@/components/ui/segmented";
import { cn } from "@/lib/cn";
import { createClient } from "@/lib/supabase/client";

type AccountRole = "admin" | "tester";
type AssignedDemo = "referee" | "player" | "club";
type NavGroup = { label: string; links: { href: string; label: string }[] };

const adminGroups: NavGroup[] = [
  {
    label: "Manage",
    links: [
      { href: "/admin", label: "Access" },
      { href: "/admin/api-keys", label: "API keys" },
    ],
  },
  {
    label: "Demos",
    links: [
      { href: "/test/player", label: "Player" },
      { href: "/test/referee", label: "Referee" },
      { href: "/test/club", label: "Club" },
    ],
  },
  { label: "Help", links: [{ href: "/docs/quickstart", label: "Quickstart" }] },
];

const demoHome: Record<AssignedDemo, string> = { player: "/test/player", referee: "/test/referee", club: "/test/club" };

// The referee demo is in Spanish, so a referee tester gets the shell in Spanish too.
const COPY = {
  en: { account: "Account", theme: "Theme", system: "System", light: "Light", dark: "Dark", logout: "Log out", loggedOut: "You are logged out.", open: "Open menu", close: "Close menu", menu: "Menu", nav: "Main" },
  es: { account: "Cuenta", theme: "Tema", system: "Sistema", light: "Claro", dark: "Oscuro", logout: "Cerrar sesión", loggedOut: "Sesión cerrada.", open: "Abrir menú", close: "Cerrar menú", menu: "Menú", nav: "Principal" },
};

export function Nav({ email, role, assignedDemo }: { email?: string; role?: AccountRole; assignedDemo?: AssignedDemo | null }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const t = COPY[role !== "admin" && assignedDemo === "referee" ? "es" : "en"];
  const groups = role === "admin" ? adminGroups : [];
  const homeHref = role === "admin" ? "/admin" : assignedDemo ? demoHome[assignedDemo] : "/login";

  async function logout() {
    const { error } = await createClient().auth.signOut();
    if (error) {
      toast.error(error.message);
      return;
    }
    toast.success(t.loggedOut);
    router.push("/login");
    router.refresh();
  }

  // "/admin" is also the prefix of "/admin/api-keys", so it only matches exactly.
  function isActive(href: string) {
    return pathname === href || (href !== "/admin" && pathname.startsWith(`${href}/`));
  }

  return (
    <header className="sticky top-0 z-30 border-b border-border bg-surface">
      <div className="mx-auto flex h-14 max-w-6xl items-center gap-6 px-4 sm:px-6">
        <Link href={homeHref} className="rounded-field">
          <Brand />
        </Link>

        {groups.length > 0 ? (
          <nav aria-label={t.nav} className="hidden h-full items-center md:flex">
            {groups.map((group, index) => (
              <ul key={group.label} aria-label={group.label} className={cn("flex items-center", index > 0 && "ml-3 border-l border-border pl-3")}>
                {group.links.map((link) => (
                  <li key={link.href}>
                    <Link
                      href={link.href}
                      aria-current={isActive(link.href) ? "page" : undefined}
                      className={cn(
                        "flex h-9 items-center rounded-field px-3 text-sm font-medium transition-colors",
                        isActive(link.href) ? "bg-elevated font-semibold text-ink" : "text-muted hover:text-ink",
                      )}
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            ))}
          </nav>
        ) : null}

        <div className={cn("ml-auto", groups.length > 0 && "hidden md:block")}>
          <DropdownMenu.Root>
            <DropdownMenu.Trigger className={buttonVariants({ variant: "ghost", size: "icon" })} aria-label={t.account}>
              <CircleUser aria-hidden="true" />
            </DropdownMenu.Trigger>
            <DropdownMenu.Portal>
              <DropdownMenu.Content
                align="end"
                sideOffset={6}
                className="z-50 w-64 origin-(--radix-dropdown-menu-content-transform-origin) rounded-card border border-border bg-surface p-1 shadow-lg shadow-black/10 data-[state=open]:animate-pop"
              >
                {email ? <DropdownMenu.Label className="truncate px-3 py-2 text-sm text-muted">{email}</DropdownMenu.Label> : null}
                <DropdownMenu.Separator className="my-1 h-px bg-border" />
                <DropdownMenu.RadioGroup value={theme} onValueChange={setTheme} aria-label={t.theme}>
                  {(
                    [
                      ["system", t.system, Monitor],
                      ["light", t.light, Sun],
                      ["dark", t.dark, Moon],
                    ] as const
                  ).map(([value, label, Icon]) => (
                    <DropdownMenu.RadioItem key={value} value={value} onSelect={(event) => event.preventDefault()} className={menuItemClass}>
                      <Icon className="size-4 text-muted" aria-hidden="true" />
                      {label}
                      <DropdownMenu.ItemIndicator className="ml-auto size-1.5 rounded-full bg-primary" />
                    </DropdownMenu.RadioItem>
                  ))}
                </DropdownMenu.RadioGroup>
                <DropdownMenu.Separator className="my-1 h-px bg-border" />
                <DropdownMenu.Item onSelect={logout} className={menuItemClass}>
                  <LogOut className="size-4 text-muted" aria-hidden="true" />
                  {t.logout}
                </DropdownMenu.Item>
              </DropdownMenu.Content>
            </DropdownMenu.Portal>
          </DropdownMenu.Root>
        </div>

        {groups.length > 0 ? (
          <Dialog.Root open={isMenuOpen} onOpenChange={setIsMenuOpen}>
            <Dialog.Trigger className={buttonVariants({ variant: "ghost", size: "icon", className: "-mr-2 ml-auto md:hidden" })} aria-label={t.open}>
              <Menu aria-hidden="true" />
            </Dialog.Trigger>
            <Dialog.Portal>
              <Dialog.Overlay className="fixed inset-0 z-40 bg-black/50 data-[state=open]:animate-fade" />
              <Dialog.Content
                aria-describedby={undefined}
                className="fixed inset-y-0 right-0 z-50 flex w-[min(20rem,85vw)] flex-col overflow-y-auto border-l border-border bg-surface p-4 pb-[max(1rem,env(safe-area-inset-bottom))] data-[state=open]:animate-slide"
              >
                <div className="flex items-center justify-between">
                  <Dialog.Title className="px-3 text-base font-semibold text-ink">{t.menu}</Dialog.Title>
                  <Dialog.Close className={buttonVariants({ variant: "ghost", size: "icon" })} aria-label={t.close}>
                    <X aria-hidden="true" />
                  </Dialog.Close>
                </div>
                <nav aria-label={t.nav} className="mt-2 space-y-5">
                  {groups.map((group) => (
                    <div key={group.label}>
                      <p className="px-3 pb-1 text-sm text-faint">{group.label}</p>
                      {group.links.map((link) => (
                        <Link
                          key={link.href}
                          href={link.href}
                          onClick={() => setIsMenuOpen(false)}
                          aria-current={isActive(link.href) ? "page" : undefined}
                          className={cn(
                            "flex h-11 items-center rounded-field px-3 text-base font-medium",
                            isActive(link.href) ? "bg-elevated font-semibold text-ink" : "text-muted",
                          )}
                        >
                          {link.label}
                        </Link>
                      ))}
                    </div>
                  ))}
                </nav>
                <div className="mt-auto space-y-3 border-t border-border pt-4">
                  {email ? <p className="truncate px-3 text-sm text-muted">{email}</p> : null}
                  <Segmented
                    aria-label={t.theme}
                    value={theme ?? "system"}
                    onValueChange={setTheme}
                    options={[
                      { value: "system", label: t.system },
                      { value: "light", label: t.light },
                      { value: "dark", label: t.dark },
                    ]}
                  />
                  <button type="button" onClick={logout} className={buttonVariants({ variant: "secondary", className: "w-full" })}>
                    <LogOut aria-hidden="true" />
                    {t.logout}
                  </button>
                </div>
              </Dialog.Content>
            </Dialog.Portal>
          </Dialog.Root>
        ) : null}
      </div>
    </header>
  );
}

const menuItemClass =
  "flex h-10 cursor-default items-center gap-3 rounded-field px-3 text-sm font-medium text-ink outline-none select-none data-[highlighted]:bg-elevated";
