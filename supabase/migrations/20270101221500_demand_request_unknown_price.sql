-- A customer can ask for something whose price nobody knows. Until now the
-- column could not be empty, so the app would have had to write down a price of
-- 0 that nobody gave. Empty means "not known", and a total leaves it out.
alter table public.demand_requests alter column value_cents drop not null;

comment on column public.demand_requests.value_cents is
  'What the thing they asked for would have sold for. Empty means nobody knows.';
