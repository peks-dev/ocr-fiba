import type { Metadata } from "next";

import { AccountKeysPanel } from "@/components/account-keys-panel";
import { ApiKeysPanel } from "@/components/api-keys-panel";
import { PageHeader } from "@/components/demo-header";

export const metadata: Metadata = { title: "API keys" };

export default function ApiKeysPage() {
  return (
    <div className="space-y-6 sm:space-y-8">
      <PageHeader title="API keys" description="Keys are for programs that call the OCR API. The demos on this site use your login and don't need one." />
      <ApiKeysPanel />
      <AccountKeysPanel />
    </div>
  );
}
