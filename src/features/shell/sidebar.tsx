import { CalibrationCard } from "./calibration-card";
import { ShellNav } from "./shell-nav";
import type { ShellData } from "./types";

type SidebarProps = Pick<ShellData, "badges" | "calibration">;

/**
 * The left column on wide screens. It stays put while the page scrolls, and
 * scrolls by itself when the window is too short to show all of it.
 */
export function Sidebar({ badges, calibration }: SidebarProps) {
  return (
    <div className="sticky top-14 hidden h-[calc(100dvh-3.5rem)] w-62 shrink-0 flex-col gap-6 self-start overflow-y-auto border-r border-border bg-bg px-3 py-5 md:flex">
      <ShellNav badges={badges} />
      <div className="mt-auto">
        <CalibrationCard calibration={calibration} />
      </div>
    </div>
  );
}
