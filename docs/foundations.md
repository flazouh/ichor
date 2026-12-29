# Foundations

Each is a closed set, and an app picks from it by name. The Foundations pages of the gallery are drawn from the same lists.

| Set | Steps |
|---|---|
| `Space` | None 0, Hair 1, Xxs 2, Xs 4, Sm 6, Md 8, Lg 12, Xl 16, Xxl 24, Xxxl 32 |
| `Corner` | Xs 4, Sm 6, Md 8, Lg 12, Xl 16 |
| `Span`, for widths and heights | Fill, Hug, Xxs 104, Xs 160, Sm 200, Md 280, Lg 400, Xl 520, Xxl 640 |
| `Role` | Display 24, Title 15, Subtitle 13, Body 12, Caption 11, Micro 10 |
| `Weight` | Normal, Semibold, Bold |
| `Ink` | Main, Muted, Danger |
| `Tint` | Hover, Field, FieldHot, Selected, Fill, Well, Press, Bold |
| `Motion` | Fast 80 ms, Moderate 160 ms, Reveal 220 ms, Slow 240 ms |
| `Hue` | Gray, Blue, Green, Amber, Orange, Red, Pink, Purple, Teal, Cyan |
| `Icon` | 94 rounded, filled icons in 12, 16, 18 and 20 pt, and a mark for each of 29 languages and 38 frameworks and tools in the colours of its project |
| `Logo` | The real logos of 43 services, for accounts and connectors |
| `Picture` | 21 pictures for the steps of a setup and for empty pages |

There is one density, the compact one. Every window zooms from 75% to 200% in steps of 5% with ⌘+, ⌘− and ⌘0 or a pinch,
and two clicks on an empty place do what they do on a title bar. An app that keeps the size says so in
`App.zoom` and `App.zoomed`. An app picks from `Space`, `Span`, `Role`, `Weight`, `Ink`, `Hue` and `Icon`.
A hue is a full fill under dark ink, or the ink of an icon on a neutral surface, never a tint under itself. Corners, tints, surfaces and
motion are picked by the parts, and an app has no way to name one in a call.

![The icons and the marks of languages and frameworks, with their names](images/icons.png)

To add an icon, name it in `tools/icons.py` and run it on a copy of Hugeicons' free set. `--add` keeps the icons that are there and adds the new ones; run `tools/languages.py` after it. What the set lacks is drawn in `tools/drawings`: a closed path is filled, and an open one is cut out of what it crosses.

The marks of the languages are drawn in `tools/languages.py`, with the colours of each project. To add one, draw it there, run it, and give
the language its file names in `ichor/text/language.blood`. Every part that names a file then
shows it.

The logos of services are the real ones. `service("Slack")` gives a row the logo of a service by its name, or its
letters when there is none. To add a logo, put its SVG file in `tools/logos`, name it in `tools/logos.py` and run it.
A logo belongs to its owner: use it to name the service, and keep its shape and its colours.

The rounded illustrations in `ichor/foundations/scenes.blood` combine filled Ichor glyphs with the cream and copper palette.
The vault, Ace welcome and Dictation setup illustrations use layered SVG drawings in `tools/scenes`. Run `python3 tools/scenes.py` after changing their shapes,
lighting or motion. The lock, approval and import share that dial. Only pass an opening state after success.
Drive `Gathering.step` with the count actually saved. Paused imports must never appear complete.
Reduced motion shows the settled state. Use `SetupPage.wordmark` only for a matching product and supply its accessible title.

A site or a person has a picture of its own that no set can hold. An app reads it, rounds its corners and hands it over as
a `Photo` in `App.photos`, and a `Project` shows it by name in `photo`, with letters until it is there. A window
lets go of a photo that the app no longer hands over.

## Rules

- One highlight per list. It glides to the row under the pointer; it is never redrawn per row.
- What is lit is what a click hits. Hit areas meet, with no dead gap between rows.
- Selecting never moves a neighbour. Labels reserve the width of their bold form.
- For Ace windows with glass, choose `Sky.Whole` behind navigation or `Sky.Dawn` for focused setup.
  Windows, sidebars, tips, news and the changelog use Copper Dark or Copper Light to match the current appearance.
  Regenerate both backgrounds with `python3 tools/sky.py`.
- Use `SideItem` without a hue for cream and copper navigation. Supply a hue only when it carries meaning.
  Use `page_card` or `page_split` beside it. Both draw an opaque edge-to-edge surface without a rim.
- Use `in_line` to align titles and controls with row text. Use `setting_choice` for a few short choices.
  It stacks on touch screens and below 520 points of available width. Keep one primary action per task.
- What floats is frosted glass: menus, pickers, dialogs and tooltips.
  Everything on it turns to thin ink that lets the glass through.
- Glass is white at 4% in the dark and 60% in the light, in a hairline of ink at 12%.
- What is under way shows one sign, the agent mark: in a button, a field, a tone or a ring.
- Glass never stands on glass. A menu opened from a dialog is solid. A list that
  opens beside a menu is the same surface as the menu.
- What floats arrives one way. It fades in, rises 4 pt and its glass grows from 90%, settling in
  220 ms; it fades out in 160 ms.
- On the page, bigger things move slower: 80, 160 and 240 ms. Exits are a tier quicker.
- A tint is mixed with the surface it stands on, and the page keeps track of which one that is.

## Where it differs from Fluid Functionalism

- No outlined button, and inputs and checkboxes are filled instead of bordered.
- The light page is one step darker, so white cards stand off it by fill.
- There is one card. In the dark it is a flat fill with no hairline and no shadow, and a tile is the same card.
- The accent is `#006DF0` and also fills the primary button, which is neutral in the reference.
- The light secondary grey is darker, for contrast.
- Floating surfaces are frosted glass, and open and close one way. The reference raises them on solid surfaces and inverts its tooltips.
- The system font instead of Inter. A selected label crossfades between two weights.
- The focus ring is the engine's own, in neutral ink.
- A context menu opens with Control and a click, or Shift+F10. On macOS the engine does not pass
  the right mouse button to an app.
- The table of contents marks the section you pass as `current`; it does not watch the scroll.

## What the engine leaves out

- It cannot scale what is drawn. Glass grows, and the contents only fade and rise.
- It moves on springs, not curves.
- The blur has one fixed strength, and exists only on the Mac.
- The glass takes the colour of what it covers, so in the dark its grey text is weak over a bright
  picture. Tint such a page before you float a menu on it.
- It does not tell an app that files are held over its window, so the app says so to `drop_target`.
