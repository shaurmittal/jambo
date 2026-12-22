import { CalibrationCard } from "./calibration-card";
import { ShellNav } from "./shell-nav";
import type { ShellData } from "./types";

/** The sidebar, plus the store and user details that do not fit the top bar. */
export function DrawerContent({ store, user, badges, calibration }: ShellData) {
  return (
    <>
      {/* The right padding keeps long names clear of the close button. */}
      <div className="pr-10 pl-3">
        <p className="text-body font-semibold text-ink">{store.name}</p>
        <p className="text-small text-ink-muted">{store.label}</p>
        <p className="text-small text-ink-muted">{user.name}</p>
      </div>
      <ShellNav badges={badges} />
      <div className="mt-auto">
        <CalibrationCard calibration={calibration} />
      </div>
    </>
  );
}
