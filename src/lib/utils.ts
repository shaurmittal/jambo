import { createCn } from "cn/config";

/**
 * Joins class names and, when two Tailwind classes set the same thing, keeps
 * the last one: `cn("px-2", "px-4")` gives `"px-4"`.
 *
 * It has to be told about the class names Jambo adds in
 * `src/app/globals.css`. Without this list it mistakes `text-body` (a size)
 * for a color and silently drops it next to `text-ink`. When you add a text
 * size, radius or shadow there, add its name here too.
 *
 * Always import `cn` from "@/lib/utils", never straight from "cn". The
 * `shadcn add` command writes the "cn" import, so change it in new components.
 */
export const cn = createCn({
  extend: {
    theme: {
      text: [
        "greeting",
        "kpi",
        "title",
        "body",
        "small",
        "label",
        "chip",
        "caption",
      ],
      radius: ["card", "panel", "control"],
      shadow: ["card", "popover"],
    },
  },
});
