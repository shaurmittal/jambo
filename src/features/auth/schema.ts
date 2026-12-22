import { z } from "zod";

/** The one field of the login form. Trims it and makes it lower case first. */
export const signInLinkSchema = z.object({
  email: z
    .string()
    .trim()
    .toLowerCase()
    .pipe(z.email("Enter an email address like name@example.com.")),
});
