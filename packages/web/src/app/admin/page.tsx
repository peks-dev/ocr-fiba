import type { Metadata } from "next";
import { revalidatePath } from "next/cache";
import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { PageHeader } from "@/components/demo-header";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardHeader } from "@/components/ui/card";
import { Field, Input } from "@/components/ui/input";
import { LocalTime } from "@/components/ui/local-time";
import { SubmitButton } from "@/components/ui/submit-button";
import { DEMOS, requireAdminAccount, type AssignedDemo } from "@/lib/auth/account";
import { resolveAppOrigin } from "@/lib/auth/origin";
import { createAdminClient } from "@/lib/supabase/admin";

export const metadata: Metadata = { title: "Access" };

const demoInfo: Record<AssignedDemo, { label: string; description: string }> = {
  referee: { label: "Referee", description: "Correct a scoresheet and send it to the league (in Spanish)." },
  player: { label: "Player", description: "Save your own games and follow your averages." },
  club: { label: "Club", description: "Build a roster and compare players across games." },
};

export default async function AdminPage({ searchParams }: { searchParams: Promise<{ error?: string; invited?: string }> }) {
  const [, params] = await Promise.all([requireAdminAccount(), searchParams]);
  const admin = createAdminClient();
  const [{ data: invitations }, { data: accounts }] = await Promise.all([
    admin
      .from("admin_invitations")
      .select("id,email,assigned_demo,status,created_at,accepted_at,error_message")
      .order("created_at", { ascending: false })
      .limit(25),
    admin
      .from("accounts")
      .select("id,email,role,assigned_demo,created_at,accepted_at")
      .order("created_at", { ascending: false })
      .limit(25),
  ]);

  return (
    <div className="space-y-6 sm:space-y-8">
      <PageHeader title="Access" description="Invite testers and choose the one demo each of them can open." />

      {params.error ? <Alert tone="danger">{params.error}</Alert> : null}
      {params.invited ? <Alert tone="success">Invitation sent to {params.invited}.</Alert> : null}

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <Card className="p-5 sm:p-6">
          <CardHeader title="Invite a tester" description="They get an email with a link to set their password." />
          <form action={inviteTester} className="mt-5 space-y-5">
            <Field label="Email">
              <Input name="email" type="email" required autoComplete="off" placeholder="tester@example.com" />
            </Field>
            <fieldset>
              <legend className="mb-1.5 text-sm font-medium text-ink">Demo</legend>
              <div className="divide-y divide-border rounded-card border border-border">
                {DEMOS.map((demo) => (
                  <label key={demo} className="flex items-start gap-3 px-3.5 py-3 transition-colors first:rounded-t-card last:rounded-b-card hover:bg-elevated has-checked:bg-primary/8">
                    <input type="radio" name="assigned_demo" value={demo} required defaultChecked={demo === "player"} className="mt-0.5 size-4 shrink-0 accent-primary" />
                    <span>
                      <span className="block text-sm font-semibold text-ink">{demoInfo[demo].label}</span>
                      <span className="mt-0.5 block text-sm text-muted">{demoInfo[demo].description}</span>
                    </span>
                  </label>
                ))}
              </div>
            </fieldset>
            <SubmitButton pendingLabel="Sending invitation" className="w-full">
              Send invitation
            </SubmitButton>
          </form>
        </Card>

        <Card className="p-5 sm:p-6">
          <CardHeader title="Recent invitations" />
          {!invitations?.length ? (
            <p className="mt-4 text-sm text-muted">No invitations yet. The ones you send appear here with their status.</p>
          ) : (
            <ul className="mt-3 divide-y divide-border">
              {invitations.map((invitation) => (
                <li key={invitation.id} className="py-3.5 last:pb-0">
                  <div className="flex items-start justify-between gap-3">
                    <p className="min-w-0 truncate text-sm font-semibold text-ink">{invitation.email}</p>
                    <InvitationBadge status={invitation.status} />
                  </div>
                  <p className="mt-0.5 text-sm text-muted">
                    {demoInfo[invitation.assigned_demo as AssignedDemo]?.label ?? invitation.assigned_demo}, <LocalTime value={invitation.created_at} />
                  </p>
                  {invitation.error_message ? <p className="mt-1 text-sm text-danger">{invitation.error_message}</p> : null}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card>
        <CardHeader title="Recent accounts" className="p-5 pb-3 sm:px-6 sm:pt-6" />
        <table className="w-full table-fixed text-left text-sm">
          <thead>
            <tr className="border-y border-border text-muted">
              <th className="px-5 py-2.5 font-medium sm:px-6">Email</th>
              <th className="w-24 px-3 py-2.5 font-medium">Role</th>
              <th className="hidden w-44 px-3 py-2.5 font-medium sm:table-cell">Demo</th>
              <th className="hidden w-56 px-3 py-2.5 font-medium md:table-cell">Accepted</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {(accounts || []).map((item) => {
              const demo = item.assigned_demo ? (demoInfo[item.assigned_demo as AssignedDemo]?.label ?? item.assigned_demo) : null;
              return (
                <tr key={item.id}>
                  <td className="px-5 py-3 sm:px-6">
                    <span className="block truncate font-medium text-ink">{item.email}</span>
                    {demo ? <span className="block text-muted sm:hidden">{demo}</span> : null}
                  </td>
                  <td className="px-3 py-3 text-muted capitalize">{item.role}</td>
                  <td className="hidden px-3 py-3 text-muted sm:table-cell">{demo ?? "All"}</td>
                  <td className="hidden px-3 py-3 text-muted md:table-cell">{item.accepted_at ? <LocalTime value={item.accepted_at} /> : "Not yet"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

function InvitationBadge({ status }: { status: string }) {
  if (status === "accepted") return <Badge tone="success">Accepted</Badge>;
  if (status === "failed") return <Badge tone="danger">Failed</Badge>;
  if (status === "invited") return <Badge tone="primary">Pending</Badge>;
  return <Badge className="capitalize">{status}</Badge>;
}

async function inviteTester(formData: FormData) {
  "use server";

  const { account } = await requireAdminAccount();
  const email = String(formData.get("email") || "").trim().toLowerCase();
  const assignedDemo = String(formData.get("assigned_demo") || "") as AssignedDemo;

  if (!email || !DEMOS.includes(assignedDemo)) {
    return redirectWithMessage("Enter a valid email and choose a demo.");
  }

  const requestHeaders = await headers();
  const origin = resolveAppOrigin(requestHeaders);
  const admin = createAdminClient();
  const now = new Date().toISOString();

  const { data: invitation } = await admin
    .from("admin_invitations")
    .insert({ email, assigned_demo: assignedDemo, status: "invited", invited_by: account.id, created_at: now, updated_at: now })
    .select("id")
    .single();

  const { error } = await admin.auth.admin.inviteUserByEmail(email, {
    data: {
      role: "tester",
      assigned_demo: assignedDemo,
      invited_by: account.id,
      invitation_id: invitation?.id,
    },
    redirectTo: `${origin}/auth/invite`,
  });

  if (error) {
    if (invitation?.id) {
      await admin.from("admin_invitations").update({ status: "failed", error_message: error.message, updated_at: new Date().toISOString() }).eq("id", invitation.id);
    }
    return redirectWithMessage("Could not send the invitation. Check whether this person already has an account, then review the Supabase Auth email settings.");
  }

  revalidatePath("/admin");
  return redirectWithMessage(undefined, email);
}

function redirectWithMessage(error?: string, invited?: string): never {
  const params = new URLSearchParams();
  if (error) params.set("error", error);
  if (invited) params.set("invited", invited);
  redirect(`/admin?${params.toString()}`);
}
