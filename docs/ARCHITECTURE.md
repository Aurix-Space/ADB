# Architecture and public multi-device roadmap

## Phase 1 included in this package
- Local MCP server using stdio.
- Fixed, read-only ADB command set.
- Eleven diagnostic tools.
- Multiple attached devices supported by explicit `device_id` selection.
- No arbitrary shell-command tool, no device writes, no cloud persistence.
- Automated unit tests using mocked ADB output.

## Intended public architecture (design only; not deployed here)
1. ChatGPT-compatible hosted MCP service over HTTPS.
2. User authentication and short-lived scoped tokens at the hosted service.
3. A separately installed local desktop bridge on each user's computer.
4. The bridge pairs to the user's account and only accepts authenticated,
   scoped diagnostic requests for devices attached to that same computer.
5. Per-user and per-device isolation; no shared ADB daemon across tenants.
6. Minimal telemetry, explicit consent, short retention, redaction of serials
   and other identifiers, rate limits, audit events, and revocation.
7. No public inbound port on the user's PC; use an outbound authenticated
   connection from the bridge to the hosted service.

## Not implemented / not promised
- No hosted service, account system, OAuth provider, relay, installer signing,
  app-store package, public deployment, or ChatGPT app approval.
- A ZIP cannot itself grant ChatGPT web access to a USB device.
- Public release requires threat modelling, independent security review,
  privacy documentation, platform compatibility testing, and current
  OpenAI developer/partner eligibility.
