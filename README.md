# Foxfire Lodge portrait wall

The pictures on the portrait wall in **Foxfire Lodge** (a VRChat world by NeoTheFox). It's **opt-in only**:

- **Discord:** react with 🦊 on the pinned sign-up message in the server's `#🖼️lodge-wall🖼️` channel. Remove your reaction to leave.
- **Twitch:** redeem the channel-points reward **"Put me on the Lodge wall"**. Redeem **"Take me off the Lodge wall"** to leave.

Your profile picture and display name appear on the wall (and on the public images on this site) at the next update, usually within a few hours, and leaving takes effect just as fast. Want to be removed for good, or saw something that shouldn't be there? Message NeoTheFox.

## How it works

`build.py` runs in GitHub Actions (`.github/workflows/update-wall.yml`): scheduled hourly, which GitHub actually honours about 3 to 4 times a day (measured over 100 runs, Nov 2026), plus the "Run workflow" button and any push to `access/`. It reads the Discord reactions and Twitch redemptions, downloads profile pictures, builds two 2048 px sheets and a small info file, and publishes them to GitHub Pages:

| File | Contents |
| --- | --- |
| `hallway.png` | 58 portraits (10 x 6 cells of 200 x 240 px from the top-left) and their names (8 x 12 strips of 256 x 48 px from y = 1440) |
| `mosaic.png` | up to 240 faces, newest first (16 x 16 tiles of 128 px) |
| `wall.json` | `{"count": …, "updated": "…"}` for the kiosk |
| `barn-access.txt` | the rave barn's mods and DJs, copied from `access/barn-access.txt` (edit that file and push; the site updates within a few minutes) |

The world downloads these at runtime (VRChat trusts `*.github.io`), so the wall updates without re-uploading the world. These layouts are the contract for the world's portrait hallway and den mosaic (shipped in M4); the world must read them exactly as above.

Hallway order: people who joined in the last 7 days first, then everyone else in a different random order each hour. The mosaic shows everyone (newest first, up to 240).

`state/roster.json` is the list of people on the wall (platform, user id, display name, picture address, join date). `state/twitch.enc` is the Twitch token, **encrypted**; the key lives only in the repository's secrets. `blocklist.txt` keeps anyone off the wall.

## One spot per person

Someone who signs up on both Discord and Twitch gets two spots until you link their accounts. Linked people get one spot (Discord name and picture), and leaving on either platform removes them. If they leave through Twitch, their old 🦊 reaction no longer counts: to come back they redeem the join reward, or remove the reaction and add it again after the next update.

The links are private, so they live in the `WALL_ACCOUNT_LINKS` secret. GitHub never shows a secret again, so keep your own copy in `account-links.txt` (ignored by git), one person per line:

```
discord:<user id> twitch:<user id>   # optional note
```

1. `git pull`, then `python links.py` lists unlinked sign-ups with similar names. The wall's log also says how many there are.
2. Add a line for each pair you **know** is the same person. Names alone never merge anyone.
3. Upload it from PowerShell: `Get-Content -Raw account-links.txt | gh secret set WALL_ACCOUNT_LINKS`. It applies at the next update.

Tests: `python -m unittest`.

## Settings (repository → Settings → Secrets and variables → Actions)

| Name | Kind | What |
| --- | --- | --- |
| `DISCORD_BOT_TOKEN` | secret | token of the "Foxfire Lodge Wall" Discord bot (needs View Channel + Read Message History in `#🖼️lodge-wall🖼️`) |
| `DISCORD_CHANNEL_ID` | variable | id of `#lodge-wall` |
| `DISCORD_MESSAGE_ID` | variable | id of the pinned sign-up message |
| `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET` | secrets | from the Twitch developer app (redirect URL `http://localhost:3000/`) |
| `TWITCH_REFRESH_TOKEN`, `TWITCH_STATE_KEY` | secrets | from `setup/setup-twitch.ps1` (run once on your PC) |
| `WALL_ACCOUNT_LINKS` | secret | optional: which Discord and Twitch accounts are the same person (see above) |

Either platform can be left unconfigured; it's simply skipped.
