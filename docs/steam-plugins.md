# Steam – Millennium v3.8.0 setup

Misty Pines look for Steam: Millennium with the quick.css skin, library artwork and the plugins below.
Profile artwork (avatar, avatar frame, profile background/showcases) is intentionally left untouched.

## Installed Millennium plugins (v1.11.0 - 15 plugins)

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

### Profile statistics plugins (v1.11.0; avatar / profile artwork untouched)
| Plugin | Version | ID | What it adds |
|---|---|---|---|
| **FaceIt Stats** | - | `57c553750f61` | FaceIt statistics on Steam profiles |
| **Leetify Extension** | 2.2.3 | `ee88f1c52005` | Leetify CS2 stats on profiles |
| **CSStats.gg Extension** | 1.1.3 | `5a3b3a83840f` | CSStats.gg integration on profiles |
| **CS2 Profile Stats** | 0.4.5 | `1013755aa494` | Leetify / FaceIt / Steam CS2 stats on profiles |
| **CSWatch Plugin** | 1.0.0 | `c0f9737e4a5b` | CSWat.ch button on profiles |
| **Dota 2 Stats** | 2.0.0 | `f73f8fd41cdd` | Dota 2 statistics on profiles |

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
