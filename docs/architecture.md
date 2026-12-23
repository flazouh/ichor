# Architecture

```
ichor/          the library, one namespace in six folders
  foundations/  the closed sets: spacing, type, colour, motion, icons, glass
  core/         the app, the sealed page, layout, and the rig for tests
  components/   buttons, fields, menus, tables, navigation, feedback
  text/         Markdown and code
  assistant/    conversations, tool calls, the composer
  review/       diffs and the threads on them
  native/       two questions to macOS that the engine does not ask
gallery/        the site of the system, an app like any other
examples/       the smallest app
tools/          the checks, and the scripts that write icons and sky
docs/           foundations, this page, and what each part does
```

## The layers

An app sees `ichor` and never the engine, `pkg/ui`. The page it draws on is sealed: the engine's view
is a private field, and every helper that takes a number, a colour or a style is `priv`. Two things
follow. A part that lacks an option gets it here, for every app. And the library can move to another
engine without a change in an app.

Inside, each folder builds on the ones above it in the list: foundations, core, then the rest.

## The life of a part

A part is a function that draws from a value and sends messages. It keeps no state that an app would
want to know: that is a value the app owns, such as `Popup` or `DiffView`, with an event type and an
`apply`. What only the drawing needs, such as how far a fold has opened, stays in the engine.

```blood
ichor.file_diff(mut v, "file", s.patch, s.view, s.threads, { move ev => .Diff(move ev) })

.Diff(ev) => {
    let at = ichor.review(mut s.threads, ev, s.view, s.patch, me, now)
    s.view.apply(ev, s.patch)
}
```

## Tests

`Rig` runs an app without a window: it clicks, types, and says where things stand. `Studio` takes
pictures of it. `tools/check.sh` runs every check:

| Check | Catches |
|---|---|
| types, lint | what the compiler sees |
| `drift.py lib ichor` | a value outside the scales, a helper left public, an engine type in a signature |
| `drift.py app` on the gallery and the example | an app that reaches past the library |
| `lock.py` | a way for an app to leave the system that compiles |
| tests | behaviour, and gaps, corners, sizes and colours as drawn on every page |

## What is where

### foundations

The closed sets, and the only files where a raw colour, font or spring may stand.

| File | Holds |
|---|---|
| `scale.blood` | `Space`, `Corner`, `Span`, `Place`, `Tint`, `Motion` |
| `tokens.blood` | `Look`, `Role`, `Weight`, `Ink`, and the colours behind them |
| `palette.blood` | `Hue` and `emblem` |
| `sky.blood`, `artwork.blood` | the dusk sky, as artwork for what is new |
| `icons.blood`, `icon.blood` | the generated icon set, and the pen that draws it |
| `glass.blood` | the glass every floating thing is drawn on, and the way it opens and closes |
| `specimens.blood` | the foundations, drawn from their own lists |
| `theme.blood` | dark, light, or as the system is |

### core

The page an app draws on, and what every part is made with.

| File | Holds |
|---|---|
| `app.blood`, `page.blood` | `App`, `Cmds`, `Id`, `run`, the sealed `Page`, `disabled`, and `posed`, which shows a part in one state |
| `layout.blood` | `row`, `column`, `columns`, `card_row`, `scroll`, `card`, `frame`, `side`, `indent`, `text`, `prose`, `heading`, `icon` |
| `rig.blood` | `Rig` to test an app without a window, `Studio` to take pictures of it |
| `parts.blood` | what the parts share: highlights, folds, buttons on hover, measured text |

### components

The parts of any app.

| File | Holds |
|---|---|
| `whatsnew.blood` | `news` and `changelog`, the two modals that open on the sky |
| `list.blood` | `radio_group`, `checkbox_group`, `nav` |
| `button.blood` | `button`, `icon_button` |
| `controls.blood` | `switch`, `tabs`, `slider`, `range`, `input`, `field`, `select`, `setting_row`, `dismiss_layer` |
| `forms.blood` | `checkbox`, `input_group`, `input_copy`, `number_field`, `input_message` |
| `writing.blood` | `text_area` and `Writing`, the text it edits |
| `menus.blood` | `dropdown`, `context_area`, `combobox`, `autocomplete`, `command_menu`, `command_dialog` |
| `dates.blood` | `calendar`, `date_picker`, and `Day`, a date without a time zone |
| `colors.blood` | `color_panel`, `color_picker`, and `Hsv` with hex, RGB, HSL and OKLCH |
| `tables.blood` | `table` |
| `grid.blood` | `data_table` with sorting, filters, search, paging, selection and editing |
| `wayfinding.blood` | `breadcrumb`, `toolbar`, `table_of_contents`, `carousel_dots`, `sidebar`, `side_nav` |
| `status.blood` | `banner`, `confirmation`, `code_block` |
| `people.blood` | `avatar` and `avatar_stack` |
| `feedback.blood` | `tone`, `progress`, `progress_ring`, `toasts`, `tip` |
| `refs.blood` | `chip`, `chips`, `line_counts`, `attachment`, `drop_target` |
| `surfaces.blood` | `tile_grid`, `badge`, `kbd`, `keys`, `accordion`, `tooltip`, `sheet`, `dialog`, `on_shortcut` |

### text

Written text: Markdown and code.

| File | Holds |
|---|---|
| `formatted.blood` | `formatted`, Markdown as it reads, and `text_link` and `text_code` for what was pressed in it |
| `marked.blood`, `syntax.blood` | the reader of Markdown, and the one that colours code |

### assistant

The parts of an app that works with an assistant.

| File | Holds |
|---|---|
| `agent.blood` | `chat_message`, `conversation`, `thinking_indicator`, `thinking_steps`, `ask_questions`, `queued_stack`, `reveal` |
| `mark.blood` | `agent_mark`, three strokes whose shape and colour say what is under way: orange thinks, blue works or loads, purple waits for helpers. The one sign for loading |
| `composer.blood` | `model_picker`, `dictation`, `goal_card` |
| `talk.blood` | `answer`, `session_message`, `session_digest`, `quotable`, `message_finder` |
| `watch.blood` | `shown_file`, `stage`, `server_calls`, `browser_view`, `terminal`, `agent_pointer` |
| `work.blood` | `thinking_row`, `tool_call`, `changed_files`, `asked`, `helpers`, `suggestions`, `context_meter` |

### review

Reading a change and talking about it.

| File | Holds |
|---|---|
| `diff.blood` | `file_diff`, and `read_patch` in `patch.blood`, which reads what `git diff` writes |
| `review.blood` | `review_thread`, the comments on some lines of a change, and `review`, which starts and answers them. In a `file_diff` they stand under their lines |
