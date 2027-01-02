import type { Metadata } from "next";

import { DemoHeader } from "@/components/demo-header";
import { requireDemoAccess } from "@/lib/auth/account";

export const metadata: Metadata = {
  title: "Cierre de acta",
  description: "Cierra el acta del partido: extrae con OCR, cuadra los campos y envía datos estructurados a la liga.",
};

const tabs = [
  { href: "/test/referee/capture", label: "Captura", step: 1 },
  { href: "/test/referee/reconcile", label: "Corrige", step: 2 },
  { href: "/test/referee/submit", label: "Envía", step: 3 },
  { href: "/test/referee/league", label: "Liga", aside: true },
];

export default async function RefereeDemoLayout({ children }: { children: React.ReactNode }) {
  await requireDemoAccess("referee");

  return (
    <div lang="es" className="space-y-5 sm:space-y-7">
      <DemoHeader title="Cierre de acta" description="Fotografía la hoja, corrige solo lo que no cuadra y envía el partido a la liga." tabs={tabs} tabsLabel="Pasos del cierre de acta" />
      {children}
    </div>
  );
}
