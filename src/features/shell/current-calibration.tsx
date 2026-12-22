import { Suspense } from "react";
import { CalibrationCard } from "./calibration-card";
import { getShellData } from "./queries";

/**
 * The current store's calibration card, for the bottom of the sidebar. It has
 * no loading placeholder: nothing sits below it that could jump, and most
 * stores are past calibration and will never see it.
 */
export function CurrentCalibration() {
  return (
    <Suspense>
      <Card />
    </Suspense>
  );
}

async function Card() {
  const { store } = await getShellData();
  if (!store?.calibration) return null;
  return <CalibrationCard calibration={store.calibration} />;
}
