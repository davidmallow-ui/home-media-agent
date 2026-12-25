# Home Media Agent

Ask for a movie or show from your phone, and an AI agent on a small home computer finds it, asks you to confirm, downloads it and adds it to Plex.

> **Status: work in progress.** The design and files are done, and the search tool is tested. The mini PC is on order, so the full setup **has not run on real hardware yet**. I'll update this page as I build it.

I'm building this one step at a time to learn AI agents, and sharing what I learn along the way.

## How it works

<img src="docs/workflow.png" width="480" alt="Ask your phone for a movie. An AI agent does the rest. A demo movie library of public domain and Creative Commons films, above four steps. Claude app: I ask, and approve. Mini PC: runs the agent at home. qBittorrent: downloads, behind a VPN. Plex: plays it on my TV.">

<sub>Screenshot: a demo library in [Plex Lite](https://github.com/Obednal97/plex-lite), a third-party Plex app, by Obednal97 ([full credits](https://github.com/Obednal97/plex-lite/blob/main/docs/screenshots/CREDITS.md)). Resized, with text added. This image is [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), not MIT.</sub>

```mermaid
flowchart LR
  phone["Claude app<br/>on your phone"] <--> agent["Claude Code<br/>on a mini PC"]
  agent --> legal["Search tool<br/>licensed media only"]
  agent --> plex["Plex"]
  agent --> qb["qBittorrent"]
  legal -- "after you approve" --> qb
  qb --> vpn["VPN with cutoff"]
  qb --> drive[("Media drive")]
  drive --> plex --> tv["Your TV"]
```

1. You ask: *"Find me a Sherlock Holmes show."*
2. The agent checks whether Plex already has it, then offers up to five matches.
3. ✅ **You pick one and approve the download.**
4. It downloads, scans Plex and tells you when it's ready.
5. ✅ **You approve anything that gets renamed or deleted.**

## Legal sources only

**The agent is set up to download only from legal sources, and to stay out of piracy.** That's built in three ways:

1. **The search tool only knows legal sources.** It looks for public domain, Creative Commons and artist-approved media on the Internet Archive.
2. **It checks again before downloading.** If an item is missing the right licence, or is streaming-only, the tool refuses it.
3. **The agent's instructions say no.** Ask for a new release and it should tell you it can't get it, and suggest a streaming service, rental or library instead.

These limits cover the agent. qBittorrent is a general-purpose app, so anything you add to it yourself is your responsibility.

## The part I find interesting: guardrails

An agent that can download and delete files needs limits that don't depend on it behaving well.

| Risk | What limits it |
|---|---|
| Fetching something unlicensed | The search tool accepts only Internet Archive items, and checks each one's collection and licence. The agent's tool for adding other torrents is blocked. |
| Deleting the wrong thing | Every download and deletion triggers an approval prompt. Deletion starts switched off in Plex. |
| Traffic leaving outside the VPN | qBittorrent has no network except through the VPN. |
| Exposing your home network | Phone access uses Claude Code Remote Control, so no router ports are opened. |
| Reaching signed-in accounts | The optional browser setup runs as a separate assistant. The media agent gets no browser. |
| Leaking passwords | They stay in a local `.env` file the agent is told, and set, not to read. |

## Progress

- [x] Design the setup and compare hardware
- [x] Build the licensed-media search tool, with tests
- [x] Write the agent's instructions and approval rules
- [ ] Mini PC arrives: install Ubuntu and Plex
- [ ] Prove the VPN cutoff works
- [ ] First download, from request to TV
- [ ] Control it from my phone
- [ ] Clean up old media with approvals
- [ ] Optional: a signed-in browser I can use from my phone

Details in the [build log](BUILD-LOG.md).

## Set it up

You need:
- An always-on Intel or AMD computer with Ubuntu. Mine is a Beelink Mini S13 (Intel N150, 16GB memory, 500GB SSD).
- A paid Claude plan, for [Claude Code](https://code.claude.com/docs/en/setup) and [Remote Control](https://code.claude.com/docs/en/remote-control)
- A free Plex account, and a Private Internet Access (PIA) subscription
- An external drive, if you want more space

Download this repo with **Code > Download ZIP**, unzip it, open Claude Code in that folder and paste:

```text
Set this machine up as a home media agent by following SETUP.md. If this is a Mac, follow mac-trial/MAC-TRIAL.md instead. Go one step at a time, tell me in plain English what you're about to do, and ask before anything that needs my password. Never format, erase or delete anything on an attached drive. I'll type my own passwords and keys into the .env file. Start by checking this computer and telling me whether it's suitable.
```

No spare computer? The Mac version is a trial that leaves your existing media alone.

## What it can find

| Type | Source | Licence check |
|---|---|---|
| Movies | Internet Archive feature films | Marked public domain |
| TV | Internet Archive classic TV | Marked public domain |
| Music | Netlabel releases | Creative Commons |
| Concerts | Live Music Archive | From artists who allow non-commercial sharing |
| Audiobooks | LibriVox | Public domain |

It won't find current shows or new releases. Uploaders set the licence tags and some are wrong, so check anything that looks like a commercial title. Public domain status also varies by country.

## Built on

[plex-mcp-server](https://github.com/vladimir-tutin/plex-mcp-server), [downloader-mcp](https://github.com/CarlDog/downloader-mcp), [Gluetun](https://github.com/qdm12/gluetun), [qBittorrent](https://www.qbittorrent.org/), [Plex](https://www.plex.tv/) and the [Internet Archive](https://archive.org/). This project isn't affiliated with any of them.

## Good to know

- A personal learning project. Use it only for media you have the right to download.
- Back up anything you can't replace before giving any agent access to it.
- Built with Claude. MIT license, except the workflow image (CC BY-SA 4.0, credited above).
