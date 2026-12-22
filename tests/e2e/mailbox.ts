import { expect } from "@playwright/test";
import { z } from "zod";

// Local Supabase does not send real email. It hands every message to Mailpit,
// an inbox on this computer: http://127.0.0.1:54324
const MAILPIT = "http://127.0.0.1:54324/api/v1";

const searchSchema = z.object({
  messages: z.array(z.object({ ID: z.string() })),
});
const messageSchema = z.object({ Subject: z.string(), HTML: z.string() });

/** The ids of every message sent to this address. */
export async function messageIdsFor(email: string): Promise<string[]> {
  const query = encodeURIComponent(`to:"${email}"`);
  const response = await fetch(`${MAILPIT}/search?query=${query}`);
  return searchSchema
    .parse(await response.json())
    .messages.map((message) => message.ID);
}

/**
 * Waits for a message that was not there before. Mail from earlier runs stays
 * in the inbox, so call `messageIdsFor` first and pass its answer as `before`.
 */
export async function waitForNewMessage(email: string, before: string[]) {
  let newId: string | undefined;
  await expect(async () => {
    const ids = await messageIdsFor(email);
    newId = ids.find((id) => !before.includes(id));
    expect(newId, `a new email for ${email}`).toBeDefined();
  }).toPass({ timeout: 10_000 });

  const response = await fetch(`${MAILPIT}/message/${newId}`);
  return messageSchema.parse(await response.json());
}

/** The address behind the button in a sign-in email. */
export function signInLinkIn(html: string): string {
  const href = /href="([^"]*\/auth\/confirm[^"]*)"/.exec(html)?.[1];
  if (!href) throw new Error("There is no sign-in link in this email.");
  return href.replaceAll("&amp;", "&");
}
