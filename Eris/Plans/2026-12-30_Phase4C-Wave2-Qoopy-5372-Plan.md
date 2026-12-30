# Eris Wave 2 • English setup for Priconne JP

Players should be able to install Priconne JP in English and keep it updated without guessing which download to use or risking their existing game data. Both paths start from [Qoopy game 5372](https://qoopy.leadrdrk.com/).

## In scope

- **Track A · Install with Eris.** Fetch the JP game, patch and sign it on the device, guide the player through Android installation, then install the complete English pack in the same flow.
- **Track B · Install a pre-patched XAPK.** Use scheduled and manual GitHub Actions runs to fetch the game, patch it with the latest compatible `liberis.so` and bridge DEX, sign with a persistent game key, and publish a ready-to-install XAPK.
- **Updates and discovery.** Preserve signing continuity within each path. Make the correct update path clear for existing installs. Keep the Eris Android app as the primary download.
- **Source checks.** Verify what Qoopy serves for 5372, how to identify the genuine JP release, and how access differs between Android and GitHub-hosted runners. Record any unverified environments separately.

## Open questions

1. After installing the Track B XAPK, should the player use Eris for the English pack, or should the game be English-ready on its own?
2. What should Eris offer when the installed game was signed by the other track, the original publisher, or a previous device key?
3. Where should Track B publish, and how should announcements handle redistribution risk and distinguish the two downloads?
4. What fallback should players get if Qoopy is unavailable or the download cannot be verified?

## Starting point

Use the [Eris baseline](https://github.com/ImaterialC/Eris/tree/0dc1144dcabcaf716f055936956f0806824e4c17) and the [Wave 1 and 2 decisions](https://github.com/ImaterialC/A/blob/213ec1dcbd6348c356e1e24a001ec40985a4c1b8/Eris/Plans/2026-12-30_Phase4C-W5-DualBar-and-BootToast-Plan.md). The latter calls for complete English defaults, including textures and story replacement, and progress for both the overall task and the current step.