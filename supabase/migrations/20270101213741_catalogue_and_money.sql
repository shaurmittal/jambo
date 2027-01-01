-- The catalogue and the money behind it: suppliers, styles, sizes in stock,
-- weekly sales, what customers asked for, purchase orders, bills and expenses.
--
-- Everything here is for owners and managers only. Cost prices, bills and the
-- store's expenses are the owner's business, and the wages among them give pay
-- away. Staff get no rows from any of these tables.
--
-- Nobody writes these tables through the app, with one exception: an owner or a
-- manager can add a demand request ("Log a request"). The rest is filled by the
-- demo seed, and later from the store's files or its POS.
--
-- Order of this file: the fixed lists, the tables, the triggers, the RLS
-- policies, and last the table privileges.


-- ---------------------------------------------------------------------------
-- Fixed lists
-- ---------------------------------------------------------------------------

-- Each list below is also in src/lib/domain/catalog-enums.ts, and a unit test
-- fails if the two differ.

-- What sort of product a style is.
create type public.style_category as enum (
  'sneakers', 'running', 'boots', 'sandals', 'kids', 'accessories', 'apparel'
);

-- What became of a customer who asked for something the store did not have.
-- "will_wait" means they want to hear when it is back.
create type public.demand_outcome as enum ('left', 'bought_other', 'will_wait');

-- Where an order with a supplier stands.
create type public.purchase_order_status as enum ('sent', 'part_received', 'received');

-- What a bill is for.
create type public.bill_kind as enum ('supplier', 'rent', 'wages', 'utilities', 'other');

-- What the store spent money on, apart from the goods it sells.
create type public.expense_category as enum (
  'rent', 'wages', 'owner_pay', 'card_fees', 'freight', 'marketing',
  'utilities', 'software', 'insurance', 'other'
);


-- ---------------------------------------------------------------------------
-- Tables: the catalogue
-- ---------------------------------------------------------------------------

-- A company the store buys from, and its usual terms.
create table public.suppliers (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  name text not null check (trim(name) <> ''),
  -- How many days an order usually takes to arrive. How long orders really
  -- took can be worked out from purchase_orders.
  lead_time_days integer not null check (lead_time_days >= 0),
  -- How many days after the goods arrive the bill is due.
  payment_terms_days integer not null check (payment_terms_days >= 0),
  -- The smallest order the supplier accepts. Empty means there is none.
  minimum_order_cents integer check (minimum_order_cents > 0),
  order_email text,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- So other tables can point at "this supplier in this store" using both
  -- columns (see the same note on employees in the schedule migration).
  unique (id, store_id),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, name)
);

-- One product, whatever its size: "Nike Air Max 90".
create table public.styles (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  supplier_id uuid not null,
  name text not null check (trim(name) <> ''),
  category public.style_category not null,
  -- The full price, before any markdown.
  price_cents integer not null check (price_cents >= 0),
  -- What one unit costs the store.
  unit_cost_cents integer not null check (unit_cost_cents >= 0),
  -- Calendar days in the store's own time zone.
  first_stocked_on date not null,
  -- Empty means it has never sold.
  last_sold_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint styles_sold_after_stocked check (last_sold_on >= first_stocked_on),
  -- Both columns, so the supplier must belong to the same store.
  foreign key (supplier_id, store_id) references public.suppliers (id, store_id),
  unique (id, store_id),
  unique (store_id, name)
);

create index styles_supplier_id_idx on public.styles (supplier_id);

-- One size of a style, with what is on the shelf NOW. This is a snapshot, like
-- the stock list a POS gives: it says nothing about how much there was last
-- week, or since when a size has been out.
create table public.variants (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  style_id uuid not null,
  -- As printed on the box: "9.5", "2Y", "M" or "One size".
  size text not null check (trim(size) <> ''),
  -- The place of this size in the run, smallest first. Sorting the text would
  -- put "10" before "9".
  sort_order integer not null,
  on_hand integer not null check (on_hand >= 0),
  -- Units sold in the 28 days up to and including yesterday.
  sold_last_28_days integer not null check (sold_last_28_days >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (style_id, store_id)
    references public.styles (id, store_id) on delete cascade,
  unique (style_id, size)
);

create index variants_store_id_idx on public.variants (store_id);

-- How many of a style were sold in each of the last 12 full weeks.
create table public.style_weekly_sales (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  style_id uuid not null,
  -- The first of the seven days. Weeks are counted back from yesterday, so the
  -- last one is always full. This is not always the day the store's own week
  -- starts on.
  week_start_date date not null,
  units integer not null check (units >= 0),
  sales_cents integer not null check (sales_cents >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (style_id, store_id)
    references public.styles (id, store_id) on delete cascade,
  unique (style_id, week_start_date)
);

create index style_weekly_sales_store_id_week_idx
  on public.style_weekly_sales (store_id, week_start_date);


-- ---------------------------------------------------------------------------
-- Tables: missed demand
-- ---------------------------------------------------------------------------

-- Something a customer asked for that the store could not sell them. A POS
-- never sees this. Rows are only ever added: there is no way to change or
-- remove one through the app.
create table public.demand_requests (
  -- The browser chooses the id, so sending the same request twice by mistake
  -- is refused instead of counted twice.
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  requested_at timestamptz not null,
  -- Empty for something the store does not carry.
  style_id uuid,
  -- What they asked for, in words, also when style_id is filled in.
  style_name text not null
    check (trim(style_name) <> '' and char_length(style_name) <= 120),
  -- Empty when the customer did not say.
  size text check (trim(size) <> '' and char_length(size) <= 20),
  outcome public.demand_outcome not null,
  -- What they took instead, in words, if anybody noted it.
  bought_instead text
    check (trim(bought_instead) <> '' and char_length(bought_instead) <= 120),
  -- What the thing they asked for would have sold for.
  value_cents integer not null check (value_cents >= 0),
  -- Who wrote it down: "Priya".
  logged_by_name text not null
    check (trim(logged_by_name) <> '' and char_length(logged_by_name) <= 80),
  created_at timestamptz not null default now(),
  constraint demand_requests_instead_only_when_bought check (
    bought_instead is null or outcome = 'bought_other'
  ),
  -- Both columns, so the style must belong to the same store. If the style is
  -- ever removed, the request stays and keeps its name.
  foreign key (style_id, store_id)
    references public.styles (id, store_id) on delete set null (style_id)
);

create index demand_requests_store_id_requested_at_idx
  on public.demand_requests (store_id, requested_at desc);
create index demand_requests_style_id_idx on public.demand_requests (style_id);


-- ---------------------------------------------------------------------------
-- Tables: buying
-- ---------------------------------------------------------------------------

-- An order with a supplier. All three days are calendar days in the store's
-- own time zone.
create table public.purchase_orders (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  supplier_id uuid not null,
  -- "PO-1042".
  number text not null check (trim(number) <> ''),
  status public.purchase_order_status not null,
  ordered_on date not null,
  -- The day the supplier promised.
  expected_on date not null check (expected_on >= ordered_on),
  -- The day the last of it arrived. Empty while anything is still to come, so
  -- also when part of it is here.
  received_on date check (received_on >= ordered_on),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint purchase_orders_received_on_when_received check (
    (status = 'received') = (received_on is not null)
  ),
  foreign key (supplier_id, store_id) references public.suppliers (id, store_id),
  unique (id, store_id),
  unique (store_id, number)
);

create index purchase_orders_supplier_id_idx on public.purchase_orders (supplier_id);

-- One size of one style on an order.
create table public.purchase_order_lines (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  purchase_order_id uuid not null,
  style_id uuid not null,
  size text not null check (trim(size) <> ''),
  quantity integer not null check (quantity > 0),
  received_quantity integer not null default 0
    check (received_quantity between 0 and quantity),
  -- The cost agreed on this order, which may differ from the style's cost now.
  unit_cost_cents integer not null check (unit_cost_cents >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (purchase_order_id, store_id)
    references public.purchase_orders (id, store_id) on delete cascade,
  foreign key (style_id, store_id) references public.styles (id, store_id),
  unique (purchase_order_id, style_id, size)
);

create index purchase_order_lines_store_id_idx on public.purchase_order_lines (store_id);
create index purchase_order_lines_style_id_idx on public.purchase_order_lines (style_id);


-- ---------------------------------------------------------------------------
-- Tables: money
-- ---------------------------------------------------------------------------

-- Money the store owes, or has paid. This is when cash leaves the store. It is
-- NOT a list of costs: the same rent is also in `expenses`, and a supplier's
-- bill is for goods whose cost is counted when they sell. Never add bills and
-- expenses together.
create table public.bills (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- For a supplier's bill only.
  supplier_id uuid,
  -- The order a supplier's bill is for, if it is known.
  purchase_order_id uuid,
  -- Who gets the money, as written on the bill.
  payee text not null check (trim(payee) <> ''),
  kind public.bill_kind not null,
  amount_cents integer not null check (amount_cents > 0),
  due_on date not null,
  -- Empty means it is not paid yet.
  paid_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint bills_supplier_only_on_supplier_bills check (
    kind = 'supplier' or (supplier_id is null and purchase_order_id is null)
  ),
  foreign key (supplier_id, store_id) references public.suppliers (id, store_id),
  foreign key (purchase_order_id, store_id)
    references public.purchase_orders (id, store_id)
);

create index bills_store_id_due_on_idx on public.bills (store_id, due_on);
create index bills_supplier_id_idx on public.bills (supplier_id);
create index bills_purchase_order_id_idx on public.bills (purchase_order_id);

-- What running the store cost, on the day the cost belongs to. Wages are
-- counted on the day they were worked, not on payday. The goods themselves are
-- not here: their cost is cogs_cents in daily_store_metrics.
create table public.expenses (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  category public.expense_category not null,
  spent_on date not null,
  amount_cents integer not null check (amount_cents > 0),
  -- What it was for, in a few words.
  note text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index expenses_store_id_spent_on_idx on public.expenses (store_id, spent_on);


-- ---------------------------------------------------------------------------
-- Triggers
-- ---------------------------------------------------------------------------

-- Keeps updated_at correct on every edit. The function is in the tenancy
-- migration. demand_requests is only added to, so it has no updated_at.
create trigger set_updated_at before update on public.suppliers
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.styles
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.variants
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.style_weekly_sales
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.purchase_orders
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.purchase_order_lines
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.bills
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.expenses
  for each row execute function public.set_updated_at();


-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------

-- With RLS on, a row is hidden and locked unless a policy allows it. So where
-- a table has no policy for an action below, no signed-in user can do it.
alter table public.suppliers enable row level security;
alter table public.styles enable row level security;
alter table public.variants enable row level security;
alter table public.style_weekly_sales enable row level security;
alter table public.demand_requests enable row level security;
alter table public.purchase_orders enable row level security;
alter table public.purchase_order_lines enable row level security;
alter table public.bills enable row level security;
alter table public.expenses enable row level security;

create policy "Owners and managers can view suppliers"
  on public.suppliers for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view styles"
  on public.styles for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view variants"
  on public.variants for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view weekly sales"
  on public.style_weekly_sales for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view demand requests"
  on public.demand_requests for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- The one thing a person can write here. The moment may not lie ahead. Five
-- minutes are allowed for a computer whose clock runs fast.
create policy "Owners and managers can log demand requests"
  on public.demand_requests for insert to authenticated
  with check (
    public.has_store_role(store_id, array['owner', 'manager']::public.store_role[])
    and requested_at <= now() + interval '5 minutes'
  );

create policy "Owners and managers can view purchase orders"
  on public.purchase_orders for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view purchase order lines"
  on public.purchase_order_lines for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view bills"
  on public.bills for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view expenses"
  on public.expenses for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));


-- ---------------------------------------------------------------------------
-- Table privileges
-- ---------------------------------------------------------------------------

-- The second lock, as in the earlier migrations: take away everything Supabase
-- gives new tables by default, then hand back only what the policies allow.
revoke all on table public.suppliers from anon, authenticated;
revoke all on table public.styles from anon, authenticated;
revoke all on table public.variants from anon, authenticated;
revoke all on table public.style_weekly_sales from anon, authenticated;
revoke all on table public.demand_requests from anon, authenticated;
revoke all on table public.purchase_orders from anon, authenticated;
revoke all on table public.purchase_order_lines from anon, authenticated;
revoke all on table public.bills from anon, authenticated;
revoke all on table public.expenses from anon, authenticated;

grant select on table public.suppliers to authenticated;
grant select on table public.styles to authenticated;
grant select on table public.variants to authenticated;
grant select on table public.style_weekly_sales to authenticated;
grant select on table public.purchase_orders to authenticated;
grant select on table public.purchase_order_lines to authenticated;
grant select on table public.bills to authenticated;
grant select on table public.expenses to authenticated;

-- Look and add. No update, no delete. created_at is left out, so it is always
-- the moment the database got the row.
grant select on table public.demand_requests to authenticated;
grant insert (
  id, store_id, requested_at, style_id, style_name, size, outcome,
  bought_instead, value_cents, logged_by_name
) on table public.demand_requests to authenticated;

-- The secret key, used only by offline scripts, keeps full access.
grant all on table public.suppliers to service_role;
grant all on table public.styles to service_role;
grant all on table public.variants to service_role;
grant all on table public.style_weekly_sales to service_role;
grant all on table public.demand_requests to service_role;
grant all on table public.purchase_orders to service_role;
grant all on table public.purchase_order_lines to service_role;
grant all on table public.bills to service_role;
grant all on table public.expenses to service_role;
