create table public.transactions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  profile_type text not null check (profile_type in ('personal', 'business')),
  transaction_date date not null,
  description text not null check (char_length(description) between 1 and 200),
  category text not null check (char_length(category) between 1 and 100),
  direction text not null check (direction in ('income', 'expense')),
  amount numeric(14, 2) not null check (amount > 0),
  currency text not null default 'USD' check (currency = 'USD'),
  created_at timestamptz not null default now()
);

create index transactions_user_profile_date_idx
  on public.transactions (user_id, profile_type, transaction_date desc);

alter table public.transactions enable row level security;
grant select, insert, update, delete on public.transactions to authenticated;

create policy "Users read their own transactions"
  on public.transactions for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "Users create their own transactions"
  on public.transactions for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "Users update their own transactions"
  on public.transactions for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy "Users delete their own transactions"
  on public.transactions for delete to authenticated
  using ((select auth.uid()) = user_id);
