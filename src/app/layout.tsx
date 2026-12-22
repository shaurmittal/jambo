import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { Toaster } from "@/components/ui/sonner";
import "./globals.css";

// No "weight" option: Inter then loads as a variable font, so every weight
// works, including the 650 used for greetings and KPI numbers.
const inter = Inter({
  variable: "--font-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  // A page that sets the title "Today" shows as "Today · Jambo" in the tab.
  title: { default: "Jambo", template: "%s · Jambo" },
  description:
    "The unofficial manager for independent shoe and apparel stores.",
  icons: { icon: { url: "/brand/jambo-bear.svg", type: "image/svg+xml" } },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col">
        {children}
        <Toaster />
      </body>
    </html>
  );
}
