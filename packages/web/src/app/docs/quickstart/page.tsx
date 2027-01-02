import type { Metadata } from "next";

import { PageHeader } from "@/components/demo-header";
import { CodeBlock } from "@/components/code-block";
import { siteConfig } from "@/lib/env";

export const metadata: Metadata = { title: "Quickstart" };

const apiExample = `curl -X POST "${siteConfig.apiBaseUrl}/v1/runs/upload" \\
  -H "Authorization: Bearer ocr_live_xxxxx" \\
  -F "file=@dataset/sheet-002/Panteras-vs-mambas.jpg"`;

const pollExample = `curl "${siteConfig.apiBaseUrl}/v1/runs/{run_id}" \\
  -H "Authorization: Bearer ocr_live_xxxxx"`;

const resultExample = `curl "${siteConfig.apiBaseUrl}/v1/runs/{run_id}/result" \\
  -H "Authorization: Bearer ocr_live_xxxxx"`;

const mcpExample = `{
  "mcpServers": {
    "fiba-ocr": {
      "url": "http://localhost:8001/mcp",
      "headers": {
        "Authorization": "Bearer ocr_live_xxxxx"
      }
    }
  }
}`;

const serviceExample = `# API
uv run ocr-api

# MCP HTTP server, when validating MCP locally
uv run python mcp_server.py`;

const steps = [
  { title: "Start the local services", blocks: [{ label: "Terminal", code: serviceExample }] },
  { title: "Submit a scoresheet", blocks: [{ label: "Upload", code: apiExample }] },
  {
    title: "Poll the run and fetch the result",
    description: "Repeat the first call until the status is completed, then request the result.",
    blocks: [
      { label: "Status", code: pollExample },
      { label: "Result", code: resultExample },
    ],
  },
  {
    title: "Connect an MCP client",
    description: "Use the same API key as the bearer token.",
    blocks: [{ label: "MCP config", code: mcpExample }],
  },
];

export default function QuickstartPage() {
  return (
    <article className="max-w-3xl space-y-8 sm:space-y-10">
      <PageHeader
        title="Quickstart"
        description={
          <>
            Call the OCR API and the MCP server with an API key. An administrator issues keys; replace <code className="font-mono text-sm text-ink">ocr_live_xxxxx</code> with yours.
          </>
        }
      />
      <ol className="space-y-8 sm:space-y-10">
        {steps.map((step, index) => (
          <li key={step.title}>
            <h2 className="flex items-baseline gap-3 text-lg font-semibold tracking-tight text-ink">
              <span className="font-score text-xl text-primary">{index + 1}</span>
              {step.title}
            </h2>
            {step.description ? <p className="mt-1 text-sm leading-6 text-muted">{step.description}</p> : null}
            <div className="mt-3 space-y-3">
              {step.blocks.map((block) => (
                <CodeBlock key={block.label} label={block.label}>
                  {block.code}
                </CodeBlock>
              ))}
            </div>
          </li>
        ))}
      </ol>
    </article>
  );
}
