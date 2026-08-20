# PEARL 1.0.7

## Intel / Danger persistence

- Fixed monitored Intel channels being cleared during startup when `save_settings()` ran before `intel_channel_list` had been populated.
- Before the Intel channel UI is ready, persistence now reads the already stored `intel_selected_channels` instead of treating an empty widget as an intentional empty selection.
- Intel rule editors and sound selection now save automatically with a short debounce.
- Channel selection, Danger characters/range, channel-name filters and alert volume remain automatically persisted.
- Removed the redundant manual **Save Intel Settings** button.

## Map first-open layout

- The map tab now applies healthy proportions after it becomes visible, not while its splitters are still inside a hidden tab.
- First-open target is approximately 15% Intel/ZKill, 60% live map and 25% route/panel controls.
- ZKill and Intel keep an even vertical split by default.
- A snapshot of splitter names that were genuinely stored at process startup prevents generic boot-time saves from turning temporary hidden-tab geometry into a user preference.
- Existing saved splitter sizes remain authoritative and are not reset.

## ESI

No authenticated ESI scope was added, removed or changed. Total remains 14.
