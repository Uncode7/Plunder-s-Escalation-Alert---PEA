# PEARL 0.8.3 — Preview sharing and offline-profile cleanup

PEARL 0.8.3 focuses on the multibox Preview workflow. Direct hotkeys are genuinely reusable across multiple characters, offline accounts stop cluttering operational lists while retaining every saved setting, and crops/layouts become portable templates that can be applied to different account groups.

## Preview behavior

- Repeated direct hotkeys are valid and cycle only through open matching clients in configured hotswap order.
- Closed-account hotkeys remain stored but are not active in the Windows keyboard hook.
- Sources/Hotswap lists show online clients by default; an explicit toggle can reveal saved offline profiles for maintenance.
- A one-source crop is a universal template; multi-source sets retain exact personalized matches and reusable positional slots.
- Layouts apply reusable positions/sizes/crops to the current online group without copying character names.
- Profile schema v3 is migration-safe and preserves existing visual configuration.

No authenticated ESI permission was added, removed or changed.
