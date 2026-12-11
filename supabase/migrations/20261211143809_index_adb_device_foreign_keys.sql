create index if not exists command_jobs_device_id_idx on adb_private.command_jobs(device_id);
create index if not exists audit_events_device_id_idx on adb_private.audit_events(device_id);
