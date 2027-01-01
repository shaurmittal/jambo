import { Chip } from "@/components/ui/chip";
import { PageHeader } from "@/features/pages/page-header";
import { StatCard, StatRow } from "@/features/pages/stat-card";
import {
  lateOrders,
  moneyOnOrderCents,
  openOrders,
  ordersArrivingWithin,
  orderTiming,
  receivedOrders,
  type PurchaseOrder,
} from "@/lib/domain/purchasing";
import { formatMoney } from "@/lib/money/format";
import { OrderList } from "./order-list";
import { timingWords, toComeWords } from "./order-words";
import type { PurchasingData } from "./queries";
import { Reorders } from "./reorders";
import { SupplierFilter } from "./supplier-filter";

/** How far ahead "arriving" looks. */
const SOON_DAYS = 14;

/** The whole Purchasing page, for an owner or a manager. */
export function PurchasingPage({
  today,
  currency,
  suppliers,
  supplier,
  pending,
  approved,
  orders,
}: PurchasingData) {
  const from = supplier ? ` from ${supplier.name}` : "";
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Purchasing"
        description={
          supplier
            ? `Only ${supplier.name}: what is on its way, and what to order.`
            : "What is on its way, and what to order."
        }
      >
        <SupplierFilter
          suppliers={suppliers}
          selectedId={supplier?.id ?? null}
        />
      </PageHeader>
      <OrderStats orders={orders} today={today} currency={currency} />
      <Reorders
        // A new supplier starts a new list, without the rows decided before.
        key={supplier?.id ?? "all"}
        pending={pending}
        approved={approved}
        currency={currency}
        supplierName={supplier?.name ?? null}
      />
      <OrderList
        id="on-their-way"
        title="On their way"
        orders={openOrders(orders)}
        empty={`No order${from} is on its way.`}
        today={today}
        currency={currency}
      />
      <OrderList
        id="received"
        title="Received"
        note="The last 12 months"
        orders={receivedOrders(orders)}
        empty={`No order${from} arrived in the last 12 months.`}
        today={today}
        currency={currency}
      />
    </div>
  );
}

function OrderStats({
  orders,
  today,
  currency,
}: {
  orders: readonly PurchaseOrder[];
  today: string;
  currency: string;
}) {
  const open = openOrders(orders);
  const soon = ordersArrivingWithin(orders, today, SOON_DAYS);
  // The one promised first is the one that is most late.
  const late = lateOrders(orders, today);
  return (
    <StatRow aria-label="Orders in numbers">
      <StatCard
        label="Open orders"
        value={`${open.length}`}
        note={open.length > 0 ? toComeWords(open) : "Nothing is on its way"}
      />
      <StatCard
        label="Money on order"
        value={formatMoney(moneyOnOrderCents(orders), currency)}
        note="At cost, for what hasn't arrived"
        isMain
      />
      <StatCard
        label={`Arriving in ${SOON_DAYS} days`}
        value={`${soon.length}`}
        note={soon.length > 0 ? toComeWords(soon) : "Nothing is due"}
      />
      <StatCard
        label="Late"
        value={`${late.length}`}
        note={
          late.length > 0 ? (
            <Chip variant="danger" className="max-w-full whitespace-normal">
              {late[0].supplier},{" "}
              {timingWords(orderTiming(late[0], today)).text}
            </Chip>
          ) : (
            "No order is late"
          )
        }
      />
    </StatRow>
  );
}
