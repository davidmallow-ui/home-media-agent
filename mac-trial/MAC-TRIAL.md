# Mac trial: instructions for Claude

Goal: prove the setup on the user's Mac before they buy a mini PC.

- Any external drive (under /Volumes) may hold the user's only copy of their media. **Treat it as read-only.** Never write, move, rename, delete, format or change permissions there.
- Plex is the normal Mac app, not the container. Do not use the `plex` profile.
- In Plex, "Allow media deletion" and "Empty trash automatically after every scan" must be off.

Steps
0. Copy `mac-trial/settings.local.json` to `.claude/settings.local.json` and ask the user to restart Claude Code, so deletion is blocked for the trial.
1. Report the drive's format and free space using `mount` and `df -h` only.
2. Check Docker Desktop is running. Create `~/media-trial/config`, and in `~/media-trial/data`: `watch/{music,movies,tv,audiobooks}`, `media/{music,movies,tv,audiobooks}`, `incomplete`.
3. Copy `mac-trial/env.example` to `.env`, fill in the username and IDs, then have the user type in the PIA login themselves.
4. Run `docker compose up -d`. Walk the user through qBittorrent at http://127.0.0.1:8080: new password, bypass login for localhost, API key, categories, one monitored folder per watch folder, unfinished downloads in `/data/incomplete`. Then `docker compose up -d --force-recreate`.
5. Prove the VPN works: qBittorrent's public IP must differ from the Mac's, and must fail while `gluetun` is stopped. Do not download anything until both checks pass.
6. Have the user add their Plex token and API key to `.env`, add `~/media-trial/data/media/...` folders to their Plex libraries, then test one small public domain download.
7. Turn on Remote Control and repeat a search from the phone.
