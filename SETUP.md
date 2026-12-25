# Setup instructions for Claude (Ubuntu)

Set this machine up with the user, one step at a time. Explain each step in a sentence, and ask before anything that needs `sudo`.

**Safety first**
- An attached drive may hold the user's only copy of their media. Never format, repartition, erase, move or delete anything on it. If its format is not writable on Linux (APFS, Mac OS Extended), stop and explain the options.
- The user types passwords, tokens and keys into `.env` themselves. Never read or print that file.
- Never open router ports.

**Steps**
1. Check: `uname -m` (must be x86_64), Ubuntu version, memory, free space, `/dev/net/tun`, `lsblk -f`.
2. Install Docker Engine and Compose from Docker's own Ubuntu instructions. Turn off sleep. Enable SSH. Remind the user to set power-on after an outage in the BIOS and reserve this machine's IP address in the router.
3. Mount the media drive read-only first, by UUID, with `nofail`. Show the user what is on it, and agree on `MEDIA_DIR`. Switch it to writable only when they say so.
4. Create the folders in `env.example`, plus `DATA_DIR/watch/{music,movies,tv,audiobooks}` and `DATA_DIR/incomplete`. Copy `env.example` to `.env`, fill in the non-secret values, then have the user add the VPN login.
5. Run `docker compose --profile plex up -d`.
6. Walk the user through qBittorrent (`http://HOST_IP:8080`): new password, bypass login for localhost, API key, automatic torrent management, a category and a monitored folder per media type, unfinished downloads in `/data/incomplete`. Then run `docker compose up -d --force-recreate`.
7. **Prove the VPN works.** qBittorrent's public IP must differ from the machine's, and it must have no connection while `gluetun` is stopped. Repeat after a reboot. No downloads until this passes.
8. Set up Plex (`http://HOST_IP:32400/web`): libraries, then "Allow media deletion" and "Empty trash automatically after every scan" both off. Have the user add the Plex token and qBittorrent key to `.env`.
9. Test one small public domain download from search to Plex.
10. Turn on Claude Code Remote Control, keep it running across reboots, and repeat the test from the user's phone.
11. Offer to turn on media deletion only after everything works and irreplaceable files are backed up.
