import { SectionTabs, type SectionTab } from "@/components/ui/section-tabs";

export function DemoHeader({ title, description, tabs, tabsLabel }: { title: string; description: string; tabs: SectionTab[]; tabsLabel: string }) {
  return (
    <header>
      <h1 className="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">{title}</h1>
      <p className="mt-1.5 hidden max-w-2xl text-base text-muted sm:block">{description}</p>
      <div className="mt-3 sm:mt-5">
        <SectionTabs tabs={tabs} label={tabsLabel} />
      </div>
    </header>
  );
}

export function PageHeader({ title, description }: { title: string; description: React.ReactNode }) {
  return (
    <header>
      <h1 className="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">{title}</h1>
      <p className="mt-1.5 max-w-2xl text-base leading-6 text-pretty text-muted">{description}</p>
    </header>
  );
}
