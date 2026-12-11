-- Universal Android ADB: private bridge registry and read-only job queue.
-- All access is mediated by the authenticated server; no client-facing table grants.

create schema if not exists adb_private;
revoke all on schema adb_private from public, anon, authenticated;
grant usage on schema adb_private to service_role;

create table adb_private.devices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  bridge_id uuid not null,
  display_name text not null check (char_length(display_name) between 1 and 80),
  platform text not null check (platform in ('windows', 'macos', 'linux')),
  device_serial_hash text not null check (char_length(device_serial_hash) = 64),
  manufacturer text,
  model text,
  android_version text,
  status text not null default 'offline' check (status in ('online', 'offline', 'revoked')),
  last_seen_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (user_id, bridge_id, device_serial_hash)
);

create table adb_private.pairing_codes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  code_hash text not null unique check (char_length(code_hash) = 64),
  expires_at timestamptz not null,
  consumed_at timestamptz,
  created_at timestamptz not null default now(),
  check (expires_at > created_at)
);

create table adb_private.bridge_credentials (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  bridge_id uuid not null,
  token_hash text not null unique check (char_length(token_hash) = 64),
  expires_at timestamptz not null,
  revoked_at timestamptz,
  last_used_at timestamptz,
  created_at timestamptz not null default now()
);

create table adb_private.command_jobs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  device_id uuid not null references adb_private.devices(id) on delete cascade,
  operation text not null check (operation in (
    'get_device_info', 'get_android_version', 'get_build_info',
    'get_fingerprint_info', 'get_cpu_info', 'get_battery_info',
    'get_storage_info', 'get_memory_info', 'get_display_info',
    'get_device_status'
  )),
  status text not null default 'queued' check (status in ('queued', 'running', 'completed', 'failed', 'expired')),
  result jsonb,
  error_code text,
  created_at timestamptz not null default now(),
  started_at timestamptz,
  completed_at timestamptz,
  expires_at timestamptz not null default (now() + interval '90 seconds'),
  check (result is null or jsonb_typeof(result) = 'object')
);

create table adb_private.audit_events (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete set null,
  bridge_id uuid,
  device_id uuid references adb_private.devices(id) on delete set null,
  event_type text not null check (event_type in (
    'pairing_created', 'pairing_completed', 'bridge_connected',
    'bridge_disconnected', 'device_registered', 'device_revoked',
    'diagnostic_requested', 'diagnostic_completed', 'diagnostic_failed'
  )),
  metadata jsonb not null default '{}'::jsonb check (jsonb_typeof(metadata) = 'object'),
  created_at timestamptz not null default now()
);

create index devices_user_status_idx on adb_private.devices(user_id, status);
create index devices_bridge_idx on adb_private.devices(bridge_id);
create index pairing_codes_user_expiry_idx on adb_private.pairing_codes(user_id, expires_at);
create index bridge_credentials_user_expiry_idx on adb_private.bridge_credentials(user_id, expires_at) where revoked_at is null;
create index command_jobs_user_created_idx on adb_private.command_jobs(user_id, created_at desc);
create index command_jobs_queue_idx on adb_private.command_jobs(status, created_at) where status = 'queued';
create index command_jobs_expiry_idx on adb_private.command_jobs(expires_at);
create index audit_events_user_created_idx on adb_private.audit_events(user_id, created_at desc);

alter table adb_private.devices enable row level security;
alter table adb_private.pairing_codes enable row level security;
alter table adb_private.bridge_credentials enable row level security;
alter table adb_private.command_jobs enable row level security;
alter table adb_private.audit_events enable row level security;

-- No policies and no grants for anon/authenticated: clients cannot access these tables.
revoke all on all tables in schema adb_private from public, anon, authenticated;
grant select, insert, update, delete on all tables in schema adb_private to service_role;
grant usage, select on all sequences in schema adb_private to service_role;

alter default privileges in schema adb_private revoke all on tables from public, anon, authenticated;
alter default privileges in schema adb_private grant select, insert, update, delete on tables to service_role;
alter default privileges in schema adb_private revoke all on sequences from public, anon, authenticated;
alter default privileges in schema adb_private grant usage, select on sequences to service_role;
