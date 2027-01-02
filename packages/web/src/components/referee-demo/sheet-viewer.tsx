"use client";

import { useState } from "react";
import { X, ZoomIn, ZoomOut } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

const ZOOM_STEPS = [1, 1.75, 2.75, 4];

// The original photo, pinned above the fields so each correction can be
// checked against the paper without leaving the page.
export function SheetViewer({ url, onClose }: { url: string; onClose: () => void }) {
  const [zoom, setZoom] = useState(1);

  return (
    <Card className="sticky top-14 z-10 overflow-hidden shadow-lg shadow-black/10">
      <div className="h-[34dvh] overflow-auto overscroll-contain bg-elevated lg:h-[42dvh]">
        {/* eslint-disable-next-line @next/next/no-img-element -- local object URL, next/image cannot optimize it */}
        <img src={url} alt="Foto original del acta" className="block max-w-none" style={{ width: `${ZOOM_STEPS[zoom] * 100}%` }} />
      </div>
      <div className="absolute top-2 right-2 flex rounded-field border border-border bg-surface">
        <Button variant="ghost" size="icon" aria-label="Alejar" disabled={zoom === 0} onClick={() => setZoom(zoom - 1)}>
          <ZoomOut aria-hidden="true" />
        </Button>
        <Button variant="ghost" size="icon" aria-label="Acercar" disabled={zoom === ZOOM_STEPS.length - 1} onClick={() => setZoom(zoom + 1)}>
          <ZoomIn aria-hidden="true" />
        </Button>
        <Button variant="ghost" size="icon" aria-label="Cerrar foto del acta" onClick={onClose}>
          <X aria-hidden="true" />
        </Button>
      </div>
    </Card>
  );
}
