import {
  PackageIcon,
  PencilIcon,
  PlusIcon,
  TrendingUpIcon,
  TriangleAlertIcon,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { CategoryTag } from "@/components/ui/category-tag";
import { Chip } from "@/components/ui/chip";
import { Field } from "@/components/ui/field";
import { FormError } from "@/components/ui/form-error";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Row, Section } from "./section";

const buttonVariants = ["primary", "secondary", "ghost"] as const;

export function ButtonSection() {
  return (
    <Section title="Button">
      {buttonVariants.map((variant) => (
        <Row key={variant} label={variant}>
          <Button variant={variant}>Approve</Button>
          <Button variant={variant} size="sm">
            Approve
          </Button>
          <Button variant={variant}>
            <PlusIcon />
            Add shift
          </Button>
          <Button variant={variant} size="icon" aria-label={`Edit, ${variant}`}>
            <PencilIcon />
          </Button>
          <Button
            variant={variant}
            size="icon-sm"
            aria-label={`Edit, small ${variant}`}
          >
            <PencilIcon />
          </Button>
          <Button variant={variant} disabled>
            Disabled
          </Button>
          <Button variant={variant} size="sm" disabled>
            Disabled
          </Button>
        </Row>
      ))}
    </Section>
  );
}

const chips = [
  { variant: "success", text: "+8% vs last Tue" },
  { variant: "warning", text: "Target 48%" },
  { variant: "danger", text: "Out of stock" },
  { variant: "lilac", text: "Draft" },
  { variant: "brown", text: "Suggested" },
  { variant: "neutral", text: "Next 14 days" },
] as const;

export function ChipSection() {
  return (
    <Section title="Chip">
      <Row label="Plain">
        {chips.map(({ variant, text }) => (
          <Chip key={variant} variant={variant}>
            {text}
          </Chip>
        ))}
      </Row>
      <Row label="Dot">
        {chips.map(({ variant, text }) => (
          <Chip key={variant} variant={variant} dot>
            {text}
          </Chip>
        ))}
      </Row>
      <Row label="Icon">
        {chips.map(({ variant, text }) => (
          <Chip
            key={variant}
            variant={variant}
            icon={
              variant === "success" ? <TrendingUpIcon /> : <TriangleAlertIcon />
            }
          >
            {text}
          </Chip>
        ))}
      </Row>
    </Section>
  );
}

export function CardSection() {
  return (
    <Section title="Card">
      <div className="grid items-start gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Reorder Nike Air Max 90</CardTitle>
            <CardDescription>12 pairs · $1,080 · arrives Jan 6</CardDescription>
          </CardHeader>
          <CardContent>7 requests in 10 days, 4 walked out.</CardContent>
          <CardFooter>
            <Button className="flex-1">Approve</Button>
            <Button variant="secondary">Edit</Button>
            <Button variant="secondary">Skip</Button>
          </CardFooter>
        </Card>

        <Card>
          <CardHeader>
            <CategoryTag category="inventory" />
            <CardAction>
              <Chip variant="success" dot>
                7 requests · High priority
              </Chip>
            </CardAction>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-3 rounded-panel border bg-surface-inset p-4">
              <PackageIcon
                aria-hidden="true"
                className="size-5 text-ink-muted"
              />
              <div>
                <p className="font-medium">Inset panel</p>
                <p className="text-small text-ink-muted">
                  Evidence sits in here.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card size="sm">
          <CardContent>
            <p className="section-label">Sales yesterday</p>
            <p className="mt-2 text-kpi tabular-nums">$4,820</p>
            <Chip variant="success" className="mt-2">
              +8% vs last Tue
            </Chip>
          </CardContent>
        </Card>
      </div>
    </Section>
  );
}

export function InputSection() {
  return (
    <Section title="Label and input">
      <div className="grid items-start gap-4 rounded-card border bg-surface p-5 md:grid-cols-3">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-input">Store name</Label>
          <Input id="demo-input" placeholder="Northside Shoes" />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-input-invalid">Email, with an error</Label>
          <Input
            id="demo-input-invalid"
            defaultValue="maya@"
            aria-invalid
            aria-describedby="demo-input-error"
          />
          <p id="demo-input-error" className="text-small text-danger">
            Enter an email address like name@example.com.
          </p>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-input-disabled">Time zone, disabled</Label>
          <Input
            id="demo-input-disabled"
            defaultValue="America/Toronto"
            disabled
          />
        </div>
      </div>
    </Section>
  );
}

export function FieldSection() {
  return (
    <Section title="Field and date input">
      <div className="grid items-start gap-4 rounded-card border bg-surface p-5 md:grid-cols-3">
        <Field label="Hourly rate, with a hint" hint="$21.50 an hour">
          {(field) => <Input {...field} defaultValue="21,50" />}
        </Field>
        <Field
          label="Hourly rate, with an error"
          error="Type the rate as an amount, such as 21.50."
        >
          {(field) => <Input {...field} defaultValue="lots" />}
        </Field>
        <Field label="First day off">
          {(field) => (
            <Input {...field} type="date" defaultValue="2026-12-31" />
          )}
        </Field>
      </div>
    </Section>
  );
}

export function FormErrorSection() {
  return (
    <Section title="Form error">
      <div className="rounded-card border bg-surface p-5">
        <FormError message="Jambo couldn't save that change. Try again in a minute." />
      </div>
    </Section>
  );
}

export function SelectSection() {
  return (
    <Section title="Select and textarea">
      <div className="grid items-start gap-4 rounded-card border bg-surface p-5 md:grid-cols-3">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-select">Start</Label>
          <Select id="demo-select" defaultValue="10">
            <option value="10">10 AM</option>
            <option value="11">11 AM</option>
          </Select>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-select-invalid">Employee, with an error</Label>
          <Select
            id="demo-select-invalid"
            defaultValue=""
            aria-invalid
            aria-describedby="demo-select-error"
          >
            <option value="" disabled>
              Choose a person
            </option>
            <option value="sam">Sam Carter</option>
          </Select>
          <p id="demo-select-error" className="text-small text-danger">
            Choose who works it, or Open shift.
          </p>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-select-disabled">Day, disabled</Label>
          <Select id="demo-select-disabled" disabled>
            <option>Saturday, December 26</option>
          </Select>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-textarea">Note</Label>
          <Textarea id="demo-textarea" placeholder="Bring the keys" rows={2} />
        </div>
      </div>
    </Section>
  );
}
