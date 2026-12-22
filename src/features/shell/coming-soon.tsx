import { BearMark } from "@/components/bear-mark";
import { Chip } from "@/components/ui/chip";

type ComingSoonProps = {
  title: string;
  /** One sentence on what the page will do. */
  description: string;
};

/** The page behind every sidebar link that a later phase builds. */
export function ComingSoon({ title, description }: ComingSoonProps) {
  return (
    <div className="mx-auto flex max-w-md flex-col items-center py-16 text-center md:py-32">
      <BearMark size={64} />
      <h1 className="mt-6 text-greeting text-ink">{title}</h1>
      <p className="mt-2 mb-6 text-body text-balance text-ink-muted">
        {description}
      </p>
      <Chip variant="neutral">Coming soon</Chip>
    </div>
  );
}
