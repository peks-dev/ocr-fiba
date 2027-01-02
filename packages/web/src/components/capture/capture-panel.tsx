"use client";

import { useEffect, useRef, useState } from "react";
import { Camera, ImageUp, RotateCw } from "lucide-react";

import { ACCEPTED_IMAGE_TYPES, extractRunError, formatFileSize } from "@/components/ocr-capture-ui";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { cn } from "@/lib/cn";
import type { useOcrRunCapture } from "@/lib/use-ocr-run-capture";

const COPY = {
  en: {
    takePhoto: "Take photo",
    chooseImage: "Choose image",
    change: "Change",
    dropTitle: "Drop the scoresheet photo here",
    touchTitle: "Add a photo of the scoresheet",
    dropHint: "JPG, PNG or WEBP. Include all four corners and avoid shadows.",
    dropNow: "Drop to use this image",
    previewAlt: "Selected scoresheet",
    start: "Read scoresheet",
    again: "Read again",
    uploading: "Uploading the photo",
    queued: "Waiting for a free reader",
    running: "Reading the scoresheet",
    loading: "Preparing the result",
    runningHint: "Keep this page open. It usually takes a minute or more.",
    done: "Scoresheet read.",
    failed: "The scoresheet could not be read. Try again with a sharper photo.",
    retry: "Check again",
    load: "Load the result",
    run: "Run",
  },
  es: {
    takePhoto: "Tomar foto",
    chooseImage: "Elegir imagen",
    change: "Cambiar",
    dropTitle: "Suelta aquí la foto del acta",
    touchTitle: "Añade una foto del acta",
    dropHint: "JPG, PNG o WEBP. Que se vean las cuatro esquinas y sin sombras.",
    dropNow: "Suelta para usar esta imagen",
    previewAlt: "Acta seleccionada",
    start: "Leer acta",
    again: "Leer otra vez",
    uploading: "Subiendo la foto",
    queued: "Esperando turno de lectura",
    running: "Leyendo el acta",
    loading: "Preparando la corrección",
    runningHint: "Deja esta página abierta. Suele tardar un minuto o más.",
    done: "Acta leída.",
    failed: "No se pudo leer el acta. Inténtalo con una foto más nítida.",
    retry: "Comprobar de nuevo",
    load: "Continuar a corregir",
    run: "Lectura",
  },
};

type Capture = Pick<
  ReturnType<typeof useOcrRunCapture>,
  "selectedFile" | "run" | "result" | "status" | "isProcessing" | "isUploading" | "isLoadingResult" | "error" | "pollStopped" | "onFileChange" | "retryPolling" | "loadResult"
>;

export function CapturePanel({
  capture,
  locale = "en",
  title,
  description,
  onStart,
  canStart = true,
  children,
  className,
}: {
  capture: Capture;
  locale?: keyof typeof COPY;
  title: string;
  description?: string;
  onStart: () => void;
  canStart?: boolean;
  children?: React.ReactNode;
  className?: string;
}) {
  const t = COPY[locale];
  const { selectedFile, run, result, status, isProcessing, isUploading, isLoadingResult, error, pollStopped, onFileChange, retryPolling, loadResult } = capture;
  const isBusy = isUploading || isProcessing || isLoadingResult;
  const runError = status === "failed" ? extractRunError(run?.error) || t.failed : null;
  const message = error || runError;

  return (
    <Card className={cn("h-fit p-5 sm:p-6", className)}>
      <CardHeader title={title} description={description} />

      <SheetPicker file={selectedFile} onFile={onFileChange} disabled={isBusy} t={t} />

      {isBusy && !pollStopped ? (
        <RunProgress
          key={run?.run_id ?? "upload"}
          label={isUploading ? t.uploading : isLoadingResult ? t.loading : status === "running" ? t.running : t.queued}
          hint={t.runningHint}
        />
      ) : null}

      {message ? (
        <Alert
          tone="danger"
          className="mt-4"
          action={
            pollStopped ? (
              <Button size="sm" variant="secondary" onClick={retryPolling}>
                <RotateCw aria-hidden="true" />
                {t.retry}
              </Button>
            ) : undefined
          }
        >
          {message}
        </Alert>
      ) : null}

      {status === "completed" && !isLoadingResult ? (
        result && locale === "en" ? (
          <Alert tone="success" className="mt-4">
            {t.done}
          </Alert>
        ) : (
          <Button size="lg" className="mt-4 w-full" onClick={() => loadResult()}>
            {t.load}
          </Button>
        )
      ) : null}

      {!isBusy && selectedFile ? (
        <Button size="lg" variant={status === "completed" ? "secondary" : "primary"} disabled={!canStart} onClick={onStart} className="mt-4 w-full">
          {run ? t.again : t.start}
        </Button>
      ) : null}

      {children}

      {run?.run_id ? (
        <p className="mt-4 truncate text-xs text-muted">
          {t.run} <span className="font-mono">{run.run_id}</span>
        </p>
      ) : null}
    </Card>
  );
}

function SheetPicker({ file, onFile, disabled, t }: { file: File | null; onFile: (file: File | null) => void; disabled: boolean; t: (typeof COPY)["en"] }) {
  const libraryRef = useRef<HTMLInputElement | null>(null);
  const cameraRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => {
      setPreviewUrl(null);
      URL.revokeObjectURL(url);
    };
  }, [file]);

  function pick(event: React.ChangeEvent<HTMLInputElement>) {
    onFile(event.target.files?.[0] || null);
    event.target.value = ""; // allow choosing the same file twice
  }

  return (
    <div
      className={cn(
        "relative mt-5 overflow-hidden rounded-card border border-dashed transition-colors",
        file ? "border-solid border-border" : "border-faint/70",
        isDragging && "border-primary bg-primary/8",
      )}
      onDragOver={(event) => {
        event.preventDefault();
        if (!disabled) setIsDragging(true);
      }}
      onDragLeave={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setIsDragging(false);
      }}
      onDrop={(event) => {
        event.preventDefault();
        setIsDragging(false);
        if (!disabled) onFile(event.dataTransfer.files?.[0] || null);
      }}
    >
      {file ? (
        <>
          <div className="grid h-56 place-items-center bg-elevated sm:h-64">
            {previewUrl ? (
              // eslint-disable-next-line @next/next/no-img-element -- local object URL, next/image cannot optimize it
              <img src={previewUrl} alt={t.previewAlt} className="h-56 w-full object-contain sm:h-64" />
            ) : null}
          </div>
          <div className="flex items-center gap-3 border-t border-border py-2 pr-2 pl-3.5">
            <p className="min-w-0 flex-1 truncate text-sm font-medium text-ink">
              {file.name} <span className="font-normal text-muted">{formatFileSize(file.size)}</span>
            </p>
            <Button size="sm" variant="secondary" disabled={disabled} onClick={() => libraryRef.current?.click()}>
              {t.change}
            </Button>
          </div>
        </>
      ) : (
        <div className="flex min-h-56 flex-col items-center justify-center px-5 py-8 text-center sm:min-h-64">
          <p className="text-base font-semibold text-ink">
            {isDragging ? (
              t.dropNow
            ) : (
              <>
                <span className="pointer-coarse:hidden">{t.dropTitle}</span>
                <span className="hidden pointer-coarse:inline">{t.touchTitle}</span>
              </>
            )}
          </p>
          <p className="mt-1.5 max-w-72 text-sm leading-5 text-pretty text-muted">{t.dropHint}</p>
          <div className="mt-5 flex flex-wrap justify-center gap-2">
            {/* Phones get both: a camera-only input hides the photo library. */}
            <Button className="hidden pointer-coarse:inline-flex" onClick={() => cameraRef.current?.click()}>
              <Camera aria-hidden="true" />
              {t.takePhoto}
            </Button>
            <Button variant="secondary" onClick={() => libraryRef.current?.click()}>
              <ImageUp aria-hidden="true" />
              {t.chooseImage}
            </Button>
          </div>
        </div>
      )}
      <input ref={libraryRef} className="hidden" type="file" accept={ACCEPTED_IMAGE_TYPES.join(",")} onChange={pick} data-testid="sheet-library" />
      <input ref={cameraRef} className="hidden" type="file" accept={ACCEPTED_IMAGE_TYPES.join(",")} capture="environment" onChange={pick} />
    </div>
  );
}

function RunProgress({ label, hint }: { label: string; hint: string }) {
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    const startedAt = Date.now();
    const timer = window.setInterval(() => setSeconds(Math.floor((Date.now() - startedAt) / 1000)), 1000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <div className="mt-4 rounded-card border border-border px-3.5 py-3">
      <div className="flex items-baseline justify-between gap-3">
        <p role="status" className="text-sm font-semibold text-ink">
          {label}
        </p>
        <span className="font-score text-base text-muted" aria-hidden="true">
          {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
        </span>
      </div>
      <div className="mt-2.5 h-1 overflow-hidden rounded-full bg-border" aria-hidden="true">
        <div className="h-full w-1/3 animate-indeterminate rounded-full bg-primary" />
      </div>
      <p className="mt-2.5 text-sm text-muted">{hint}</p>
    </div>
  );
}
