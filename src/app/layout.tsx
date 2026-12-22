import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

// No "weight" option: Inter then loads as a variable font, so every weight
// works, including the 650 used for greetings and KPI numbers.
const inter = Inter({
  variable: "--font-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Jambo",
  description:
    "The unofficial manager for independent shoe and apparel stores.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col">{children}</body>
    </html>
  );
}
