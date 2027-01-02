"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ChevronDown } from "lucide-react";
import { toast } from "sonner";

import { CapturePanel } from "@/components/capture/capture-panel";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { PanelSkeleton } from "@/components/ui/skeleton";
import { rememberSheetImage } from "@/lib/sheet-image";
import { useOcrRunCapture } from "@/lib/use-ocr-run-capture";

import { writeDraft } from "./draft";
import { DEFAULT_REFEREE_PLUGIN_IDS, REFEREE_PLUGINS, type RefereePlugin } from "./plugins";
import type { OcrResult } from "./types";

const DEFAULT_BASE_PATH = "/test/referee";

const RULE_GROUPS: { category: RefereePlugin["category"]; title: string }[] = [
  { category: "Árbitro", title: "Cierre del partido" },
  { category: "Regla FIBA", title: "Reglas FIBA" },
  { category: "Extracción", title: "Lectura de la hoja" },
];

export function CaptureClient({ basePath = DEFAULT_BASE_PATH }: { basePath?: string }) {
  const router = useRouter();
  const [selectedPlugins, setSelectedPlugins] = useState<string[]>(DEFAULT_REFEREE_PLUGIN_IDS);

  const capture = useOcrRunCapture<OcrResult>({
    messages: {
      invalidFileType: "Sube una imagen JPG, PNG o WEBP.",
      noSession: "Tu sesión terminó. Inicia sesión de nuevo.",
      noFileSelected: "Elige primero una imagen del acta.",
      uploadStarted: "Foto subida.",
      uploadFailed: "No se pudo subir la foto.",
      runFailed: "No se pudo leer el acta.",
      pollFailed: "No se pudo comprobar el estado de la lectura.",
      resultFailed: "No se pudo cargar el resultado.",
    },
    onResultLoaded: ({ runId, result }) => {
      writeDraft(runId, result, selectedPlugins);
      if (capture.selectedFile) rememberSheetImage(runId, capture.selectedFile);
      toast.success("Acta leída. Revisa lo que no cuadra.");
      router.push(`${basePath}/reconcile`);
    },
  });
  const isBusy = capture.isUploading || capture.isProcessing || capture.isLoadingResult;
  const allSelected = selectedPlugins.length === REFEREE_PLUGINS.length;

  function togglePlugin(pluginId: string) {
    setSelectedPlugins((current) => (current.includes(pluginId) ? current.filter((id) => id !== pluginId) : [...current, pluginId]));
  }

  if (capture.isBooting) return <PanelSkeleton label="Cargando captura" />;

  return (
    <CapturePanel
      className="mx-auto max-w-xl"
      capture={capture}
      locale="es"
      title="Foto del acta"
      description="Al terminar la lectura pasas directo a corregir lo que no cuadra."
      canStart={selectedPlugins.length > 0}
      onStart={() => void capture.startOcr({ validationPlugins: selectedPlugins })}
    >
      <details className="group mt-5 border-t border-border pt-2">
        <summary className="flex min-h-11 list-none items-center gap-3 rounded-field text-sm [&::-webkit-details-marker]:hidden">
          <span className="font-semibold text-ink">Revisiones automáticas</span>
          <span className={selectedPlugins.length === 0 ? "font-medium text-danger" : "text-muted"}>
            {allSelected ? "todas activas" : selectedPlugins.length === 0 ? "activa al menos una" : `${selectedPlugins.length} de ${REFEREE_PLUGINS.length}`}
          </span>
          <ChevronDown className="ml-auto size-4 text-muted transition-transform duration-150 group-open:rotate-180" aria-hidden="true" />
        </summary>
        <div className="space-y-6 pt-3">
          {RULE_GROUPS.map((group) => (
            <fieldset key={group.category} disabled={isBusy}>
              <legend className="mb-1 text-sm font-semibold text-ink">{group.title}</legend>
              {REFEREE_PLUGINS.filter((plugin) => plugin.category === group.category).map((plugin) => (
                <label key={plugin.id} className="flex items-start gap-3 rounded-field py-2">
                  <Checkbox checked={selectedPlugins.includes(plugin.id)} onCheckedChange={() => togglePlugin(plugin.id)} />
                  <span className="min-w-0">
                    <span className="block text-sm leading-5 font-medium text-ink">{plugin.label}</span>
                    <span className="block text-sm leading-5 text-muted">{plugin.description}</span>
                  </span>
                </label>
              ))}
            </fieldset>
          ))}
          <Button variant="secondary" size="sm" disabled={isBusy} onClick={() => setSelectedPlugins(allSelected ? [] : DEFAULT_REFEREE_PLUGIN_IDS)}>
            {allSelected ? "Desactivar todas" : "Activar todas"}
          </Button>
        </div>
      </details>
    </CapturePanel>
  );
}
