import { TriangleAlertIcon } from "lucide-react";

/** Says so when the person arrived here from a sign-in link that failed. */
export async function LinkErrorNotice({
  searchParams,
}: Pick<PageProps<"/login">, "searchParams">) {
  const { error } = await searchParams;
  if (error !== "link") return null;

  return (
    <p className="flex items-start gap-2 rounded-panel bg-mustard-tint px-4 py-3 text-small text-mustard-ink">
      <TriangleAlertIcon aria-hidden className="mt-0.5 size-4 shrink-0" />
      That sign-in link has expired or was already used. Enter your email to get
      a new one.
    </p>
  );
}
