import { expect, test } from "vitest";
import { initials } from "./initials";

test.each([
  { name: "Maya Okonkwo", expected: "MO" },
  { name: "Maya", expected: "M" },
  { name: "  Maya   Okonkwo ", expected: "MO" },
  { name: "Ana Maria de la Cruz", expected: "AC" },
  { name: "maya okonkwo", expected: "MO" },
  { name: "Élodie Østergård", expected: "ÉØ" },
  // No name: the caller passes the email address.
  { name: "maya.okonkwo@example.com", expected: "M" },
  { name: "", expected: "?" },
  { name: "   ", expected: "?" },
])("'$name' gives $expected", ({ name, expected }) => {
  expect(initials(name)).toBe(expected);
});
