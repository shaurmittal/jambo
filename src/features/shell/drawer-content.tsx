import { Suspense } from "react";
import { CurrentCalibration } from "./current-calibration";
import { PlaceholderBar } from "./placeholder-bar";
import { getShellData } from "./queries";
import { ShellNav } from "./shell-nav";

/** The sidebar, plus the store and user details that do not fit the top bar. */
export function DrawerContent() {
  return (
    <>
      {/* The right padding keeps long names clear of the close button. */}
      <div className="pr-10 pl-3">
        <Suspense fallback={<StoreAndUserPlaceholder />}>
          <StoreAndUser />
        </Suspense>
      </div>
      <ShellNav />
      <div className="mt-auto">
        <CurrentCalibration />
      </div>
    </>
  );
}

async function StoreAndUser() {
  const { store, user } = await getShellData();

  return (
    <div className="wrap-anywhere">
      <p className="text-body font-semibold text-ink">
        {store ? store.name : "No store linked yet"}
      </p>
      {store && <p className="text-small text-ink-muted">{store.label}</p>}
      <p className="text-small text-ink-muted">{user.name}</p>
    </div>
  );
}

/** As tall as the three lines it stands in for, so the links stay put. */
function StoreAndUserPlaceholder() {
  return (
    <div className="flex h-15.5 flex-col justify-between py-1">
      <PlaceholderBar className="h-3.5 w-36" />
      <PlaceholderBar className="h-3 w-16" />
      <PlaceholderBar className="h-3 w-28" />
    </div>
  );
}
