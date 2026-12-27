-- Alaap: where signed-in diaries are kept. Paste this into the Supabase SQL Editor and press Run, once.
create table public.entries (
  id uuid primary key,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  at timestamptz not null,
  said text not null check (char_length(said) between 1 and 100000),
  shape text not null check (char_length(shape) <= 200000 and shape like 'data:image/jpeg;base64,%'),
  created_at timestamptz not null default now()
);
create index entries_user_at on public.entries (user_id, at);

-- Each person can only see, add and delete their own entries.
alter table public.entries enable row level security;
revoke all on public.entries from anon;
revoke all on public.entries from authenticated;
grant select, insert, delete on public.entries to authenticated;
create policy "read own" on public.entries for select to authenticated using ((select auth.uid()) = user_id);
create policy "add own" on public.entries for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "delete own" on public.entries for delete to authenticated using ((select auth.uid()) = user_id);

-- Lets a signed-in person delete their own account and every entry in it. It can never touch anyone else.
create function public.delete_my_account() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  delete from auth.users where id = auth.uid();
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
