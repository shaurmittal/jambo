import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { CategoryTag } from "@/components/ui/category-tag";
import { EmptyState } from "@/components/ui/empty-state";
import { Button } from "@/components/ui/button";
import { ChartsSection } from "./charts-section";
import {
  ButtonSection,
  CardSection,
  ChipSection,
  FieldSection,
  FormErrorSection,
  InputSection,
  SelectSection,
} from "./sections";
import {
  DialogDemo,
  DropdownMenuDemo,
  ExplainedButtonDemo,
  InfoPopoverDemo,
  NoticeDemo,
  PopoverDemo,
  SegmentedControlDemo,
  SheetDemo,
  SwatchPickerDemo,
  ToastDemo,
} from "./demos";
import { ScheduleSection } from "./schedule-section";
import { Row, Section } from "./section";
import { ColorSwatches, TextSpecimens } from "./tokens";

export const metadata: Metadata = { title: "Components" };

/** Every UI primitive on one page, to check them by eye. Development only. */
export default function ComponentsPage() {
  if (process.env.NODE_ENV !== "development") {
    notFound();
  }

  return (
    <main className="mx-auto flex w-full max-w-5xl flex-col gap-12 px-4 py-8 md:px-8">
      <header className="flex flex-col gap-1">
        <h1 className="text-greeting">Components</h1>
        <p className="text-small text-ink-muted">
          Every primitive and variant. This page only exists in development.
        </p>
      </header>

      <ButtonSection />
      <Section title="Button that says why it is off">
        <ExplainedButtonDemo />
      </Section>
      <InputSection />
      <SelectSection />
      <FieldSection />
      <FormErrorSection />
      <ChipSection />

      <Section title="Category tag">
        <Row>
          <CategoryTag category="inventory" />
          <CategoryTag category="pricing" />
          <CategoryTag category="staffing" />
        </Row>
      </Section>

      <CardSection />

      <Section title="Segmented control">
        <SegmentedControlDemo />
      </Section>

      <Section title="Swatch picker">
        <SwatchPickerDemo />
      </Section>

      <Section title="Dialog, sheet, popover and menu">
        <Row>
          <DialogDemo />
          <SheetDemo side="right" />
          <SheetDemo side="left" />
          <PopoverDemo />
          <InfoPopoverDemo />
          <DropdownMenuDemo />
        </Row>
      </Section>

      <Section title="Toast">
        <ToastDemo />
      </Section>

      <Section title="Notice">
        <NoticeDemo />
      </Section>

      <Section title="Empty state">
        <div className="grid gap-4 md:grid-cols-2">
          <EmptyState
            className="rounded-card border bg-surface"
            title="No decisions waiting"
            message="Jambo looks at your store again tonight and will have new ones in the morning."
          />
          <EmptyState
            className="rounded-card border bg-surface"
            message="Nobody is on the schedule for this week yet."
            action={<Button variant="secondary">Add a shift</Button>}
          />
        </div>
      </Section>

      <ChartsSection />

      <ScheduleSection />

      <Section title="Colors">
        <ColorSwatches />
      </Section>

      <Section title="Text sizes">
        <TextSpecimens />
      </Section>
    </main>
  );
}
