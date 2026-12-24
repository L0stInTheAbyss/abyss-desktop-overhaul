# Steam – Millennium v3.8.0 setup

Misty Pines look for Steam: Millennium with the quick.css skin, library artwork and the plugins below.
Profile artwork (avatar, avatar frame, profile background/showcases) is intentionally left untouched.

## Installed Millennium plugins (v1.12.1 - 10 general-purpose plugins)

| Plugin | Version | ID (steambrew.app/plugins) | What it adds |
|---|---|---|---|
| **Easy SteamGrid** | 4.6.3 | `2519c8a9fc97` | Quick SteamGridDB integration for library art (SGDB button in the library) |
| **HLTB for Steam** | 2.3.0 | `f685622bace6` | HowLongToBeat times on game pages |
| **Steam Librarian** | 3.0.2 | `266c815057f2` | Extra library functionality |
| **Player Count** | 1.0.0 | `a8c27aa008d9` | Live Steam player counts on library/app pages |
| **Achievement Groups** | 2.1.1 | `13f2dcc363c8` | SteamHunters achievement groups and info |
| **Collections+** | 3.1.3 | `a8f305c0bcdb` | Extra collection functionality |
| **Easy Restart / Reload for Steam** | 1.6.0 | `af2b8c89d682` | Restart / Reload UI entries in the Steam menu |
| **Recent Chats** | 0.4.1 | `702184fff38e` | Recent conversations in the Friends window |
| **Fullscreen Notifications Fix** | 1.0.1 | `84b2f76a6f1a` | Steam notifications while fullscreen non-Steam apps are focused |
| **Sortium** | 2.2.1 | `3ea0f87035a7` | Advanced library sorting based on global completion metrics |

Plugins live in `Steam\millennium\plugins\<name>\` and are enabled in `Steam\millennium\config\config.json`
under `plugins.enabledPlugins`.

### Star-format plugins (install via Millennium UI if wanted)
These are distributed as compressed `.star` bundles and have to be installed through
**Steam → Millennium → Plugins → Install a plugin** using their ID:

| Plugin | ID |
|---|---|
| Size on Disk | `e73371b61eef` |
| Taskbar Download progress | `749950a94c53` |
| Launch Options Shortcut | `adcd1b8e2096` |

## Skin & artwork
- Skin: `abyss_overhaul\assets\steam\quick.css` → `Steam\millennium\config\quick.css`
- Startup movie: `abyss_overhaul\assets\steam\misty_pines_startup.webm` → `Steam\steamui\movies\misty_pines_startup.webm`
  (rendered by `scripts/make_startup_movie.py`)
- Library artwork: `scripts/steam_grid_covers.py` fills `userdata\<id>\config\grid\`

## Removed game-specific profile plugins
FaceIt Stats, Leetify Extension, CSStats.gg Extension, CS2 Profile Stats, CSWatch Plugin and Dota 2 Stats (all CS / Dota-only)
were removed in v1.12.1. General stats are covered by Achievement Groups (SteamHunters), HLTB, Player Count and Sortium.
