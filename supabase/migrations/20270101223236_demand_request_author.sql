-- The database says when a request was written down, and by whom.
--
-- Rows here can never be changed or removed, and they count in the numbers of
-- past days. Before this, an owner or manager who called the API directly could
-- date a request in any past week and sign it with any name.
--
-- Only the secret key, which the demo seed uses, still sets both itself.

create function public.stamp_demand_request()
returns trigger
language plpgsql set search_path = ''
as $$
begin
  -- Nobody is signed in when a script writes with the secret key.
  if auth.uid() is null then
    return new;
  end if;

  new.requested_at := now();
  -- First names, as the team is called everywhere else, or the email address of
  -- somebody without a name. 80 is this column's limit.
  new.logged_by_name := left(
    coalesce(
      (
        select substring(p.full_name from '\S+')
        from public.profiles p
        where p.id = auth.uid()
      ),
      auth.jwt() ->> 'email'
    ),
    80
  );
  return new;
end;
$$;

-- Only the trigger uses this. Nobody should be able to call it directly.
revoke execute on function public.stamp_demand_request()
  from public, anon, authenticated;

create trigger stamp_demand_request before insert on public.demand_requests
  for each row execute function public.stamp_demand_request();

-- The trigger overwrites both anyway. Without the privilege, a request that
-- tries to choose them is refused instead of quietly saved with other values.
revoke insert (requested_at, logged_by_name)
  on table public.demand_requests from authenticated;

-- With a default, the app's types let an insert leave them out. The empty name
-- is not a valid one, so a script that forgets it is still refused.
alter table public.demand_requests
  alter column requested_at set default now(),
  alter column logged_by_name set default '';
