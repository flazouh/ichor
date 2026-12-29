# Architecture

```
ichor/          the library, one namespace in nine folders
  foundations/  the closed sets: spacing, type, colour, motion, icons, glass
  core/         the app, the sealed page, layout, and the rig for tests
  components/   buttons, fields, menus, tables, navigation, feedback
  text/         Markdown and code
  assistant/    conversations, tool calls, the composer
  review/       diffs, the threads on them and pull requests
  sessions/     sessions, tasks, the shell of an app, the first run
  settings/     accounts, connectors, machines, themes, shortcuts, the licence
  dictation/    speaking to an app, recordings and meetings
  native/       what the engine does not ask of macOS: the theme, pinches, the title bar's double click, spoken words
gallery/        the site of the system, an app like any other
examples/       the smallest app
tools/          the checks, and the scripts that write icons, logos, pictures and sky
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
| `icons.blood`, `brands.blood`, `icon.blood` | the generated icon set, the colours of the marks in it, and the pen that draws them |
| `logos.blood` | the generated logos of services, with their names |
| `pictures.blood`, `picture.blood` | the generated pictures, and how one moves |
| `glass.blood` | the glass every floating thing is drawn on, and the way it opens and closes |
| `specimens.blood` | the foundations, drawn from their own lists |
| `theme.blood` | dark, light, or as the system is |

### core

The page an app draws on, and what every part is made with.

| File | Holds |
|---|---|
| `app.blood`, `page.blood` | `App` with its menus in the system's bar, `Cmds` with `system_menu`, `Id`, `run`, the sealed `Page`, `disabled`, and `posed`, which shows a part in one state |
| `windows.blood` | `Window`: the windows an app has open, and the one that stands over other apps |
| `zoom.blood` | the zoom every window has, and its pill |
| `follow.blood` | `message_scroller`, a scroll that keeps to its end |
| `live.blood` | `live_region`, words a screen reader speaks when they change |
| `inspect.blood` | `inspector`, and finding what is under the pointer on a drawn page for `App.inspects` |
| `layout.blood` | `row`, `column`, `columns`, `card_row`, `scroll`, `card`, `frame`, `side`, `page_card`, `page_split`, `indent`, `text`, `prose`, `heading`, `icon` |
| `play.blood` | when a picture that moves asks for frames, rests, and starts again |
| `rig.blood` | `Rig` to test an app without a window, `Studio` to take pictures of it |
| `pieces.blood` | what many cards and rows are put together from |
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
| `writing.blood` | `text_area`, `selectable_text`, and `Writing`, the text they hold, with its undo |
| `touch.blood` | `touch_area`: the ends of a selection for a finger, and `touch_bar` |
| `menus.blood` | `dropdown`, `context_area`, `combobox`, `autocomplete`, `command_menu`, `command_dialog` |
| `menubar.blood` | `menu_strip`, a menu bar inside the window |
| `doing.blood` | `status_control`, a button that says how its work goes |
| `dates.blood` | `calendar`, `date_picker`, and `Day`, a date without a time zone |
| `colors.blood` | `color_panel`, `color_picker`, and `Hsv` with hex, RGB, HSL and OKLCH |
| `tables.blood` | `table` |
| `chart.blood` | `column_chart`, with what was not counted shown as such |
| `grid.blood` | `data_table` with sorting, filters, search, paging, selection and editing |
| `wayfinding.blood` | `breadcrumb`, `toolbar`, `table_of_contents`, `carousel_dots`, `sidebar`, `side_nav` |
| `status.blood` | `banner`, `confirmation`, `code_block` |
| `people.blood` | `avatar` and `avatar_stack` |
| `feedback.blood` | `tone`, `progress`, `progress_ring`, `toasts`, `tip` |
| `tree.blood` | `Tree`, `file_tree`: the files of a project or of a change |
| `refs.blood` | `chip`, `chips`, `line_counts`, `attachment`, `drop_target` |
| `basics.blood` | `split_button`, `skeleton`, `empty_state` |
| `bits.blood` | `link`, `toggle`, `button_group`, `tag`, `separator`, `group_box`, `steps`, `pagination`, `code_entry`, `time_field`, `rating`, `rolling`, `shimmer`, `feedback` |
| `items.blood` | `item_row` and `item_card`, which most rows with a state are drawn with |
| `filters.blood` | `filter_bar`, `confirm_delete` |
| `project.blood` | `project_badge`, `project_chip`, `project_picker` |
| `plots.blood` | `line_chart`, `spark`, `donut_chart`, `bar_list`, `candle_chart`, `radar_chart`, `flow_chart` |
| `panes.blood` | `panes`, `dock`, `title_bar`, `status_bar`, `carousel`, `popover`, `hover_card`, `long_list` |
| `frames.blood` | `window_border` and `WindowFrame`, a window drawn inside the page |
| `surfaces.blood` | `tile_grid`, `badge`, `kbd`, `keys`, `accordion`, `tooltip`, `sheet`, `dialog`, `on_shortcut` |

### text

Written text: Markdown and code.

| File | Holds |
|---|---|
| `formatted.blood` | `formatted`, Markdown as it reads, and `text_link` and `text_code` for what was pressed in it |
| `picking.blood` | `formatted_pick`, the same text with words that can be selected and copied |
| `editor.blood` | `code_editor`: colours, problems with their fixes, words to finish, hints and finding |
| `language.blood` | the languages it knows: their file names, marks and comments |
| `framework.blood` | the frameworks and tools it knows, by the names of their files |
| `marked.blood`, `syntax.blood` | the reader of Markdown, and the one that colours code |

### assistant

The parts of an app that works with an assistant.

| File | Holds |
|---|---|
| `agent.blood` | `chat_message`, `conversation`, `thinking_indicator`, `thinking_steps`, `ask_questions`, `queued_stack`, `reveal` |
| `mark.blood` | `agent_mark`, three strokes whose shape and colour say what is under way: orange thinks, blue works or loads, purple waits for helpers. The one sign for loading |
| `composer.blood` | `model_picker`, `run_settings`, `dictation`, `goal_card` |
| `talk.blood` | `answer`, `session_message`, `session_digest`, `quotable`, `message_finder` |
| `watch.blood` | `shown_file`, `stage`, `server_calls`, `browser_view`, `terminal`, `agent_pointer` |
| `run.blood` | `folded_run`, `todo_card`, `jobs` |
| `trouble.blood` | `permission`, `failure`, `out_of_credit`, `quota_ring`, `allowance`, `usage_panel`, `machine_lines` |
| `work.blood` | `thinking_row`, `tool_call`, `changed_files`, `asked`, `helpers`, `suggestions`, `context_meter` |

### review

Reading a change and talking about it.

| File | Holds |
|---|---|
| `diff.blood` | `file_diff`, and `read_patch` in `patch.blood`, which reads what `git diff` writes |
| `review.blood` | `review_thread`, the comments on some lines of a change, and `review`, which starts and answers them. In a `file_diff` they stand under their lines |
| `pull.blood` | `pull_row`, and the words every part has for how a pull request stands |
| `changes.blood` | `changes_review`, a change a file at a time, `file_page` and `file_tabs` |
| `conflict.blood` | `conflict_view`, and `read_conflicts`, which reads what `git merge` leaves |
| `merge.blood` | `pull_page`, `merge_box`, `commit_list`, `check_list`, `timeline` |

### sessions

An app that runs assistants, from its first minute to its whole window.

| File | Holds |
|---|---|
| `start.blood` | `setup_window`, `first_run`, `recent_projects`, `open_project` |
| `session.blood` | `session_head`, `session_list`, `session_card` |
| `view.blood` | `session_view`: the head, what was said and where to write; `working_row` |
| `shell.blood` | `app_rail`, `session_bar`, `agent_rows`, `app_update` |
| `details.blood` | `details_panel`, `facts` |
| `tasks.blood` | `task_board`, `task_card`, `task_row`, `task_page`, `stage_mark` |

### settings

| File | Holds |
|---|---|
| `accounts.blood` | `account_row`, `account_chip`, `account_menu`, `add_account`, `passkeys`, `passkey_card` |
| `connectors.blood` | `connector_row`, `connector_catalogue`, `connector_page`, `offer_connect`, `server_form`, `server_import` |
| `machines.blood` | `machine_row`, `machine_picker`, `machine_add`, `join_machine` |
| `themes.blood` | `theme_picker`, `theme_preview` |
| `keys.blood` | `key_recorder`, `keymap`, `key_sources`, `key_moves` |
| `licence.blood` | `licence_panel`, `locked_feature`, `about_panel`, `problem_report`, `quit_confirm` |

### dictation

| File | Holds |
|---|---|
| `voice.blood` | `voice_trail`, `voice_meter`, `permission_line`, `microphone_list`, `model_list`, `download_row`, `network_calls` |
| `overlay.blood` | `overlay`, `overlay_styles`, `insert_undo`, `bar_menu` |
| `speech.blood` | `player`, `transcript`, `dictations` |
| `meetings.blood` | `meeting_recorder`, `meeting_view`, `meeting_library` |
| `words.blood` | `word_list` |
| `setup.blood` | `voice_setup` |
