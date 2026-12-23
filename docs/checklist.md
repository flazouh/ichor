# Component checklists

What each component is in [Fluid Functionalism](https://www.fluidfunctionalism.com/), read from its own source notes, and whether `ichor` does it. Sizes are the compact ones, because compact is the only size here.

- `[x]` it is built.
- `[ ]` it is not built yet.
- **Ours** marks a deliberate difference, with the reason.

Three differences hold everywhere, so they are not repeated:

- **Fills, not outlines.** The reference draws fields, checkboxes and some buttons as a hairline on the page. Here a control always differs from its container by fill.
- **Glaze motion and glass.** Menus, dialogs and tooltips open on Glaze's curve (220 ms in, 160 ms out) and stand on frosted glass.
- **Web parts are left out.** Touch, server rendering, ARIA wiring, link rendering and reduced-motion media queries belong to a browser. The engine has its own reduced motion and its own accessibility tree.

## Accordion

- [x] The label goes from regular to semibold when open, and its width is reserved, so nothing shifts
- [x] The chevron points right and springs a quarter turn down
- [x] The chevron thickens from 1.5 to 2 while the row is open or lit
- [x] The panel opens to its real height with no overshoot, and the text fades in ahead of it
- [x] Closing is quicker than opening
- [x] One highlight glides from row to row, and rests on nothing that is open
- [x] An open row and its text are one tinted block

## Ask questions

- [x] Digits 1 to 9 answer from anywhere in the card
- [x] Up and Down move the same highlight the pointer moves, Enter picks
- [x] Left goes back, Right skips
- [x] Command and Enter commits a question with several answers
- [x] The card grows and shrinks to the next question's height
- [x] Neighbouring chosen rows merge into one block, and split again
- [x] The last row takes the reader's own words
- [x] A digit cap turns into an arrow on the lit row, because picking goes on

## Autocomplete

- [x] The value is what was typed; nothing is lit until an arrow asks
- [x] The rest of the best match stands in grey after the caret with a Tab cap
- [x] Labels that start with the text come first
- [x] The matched letters are semibold in each row
- [x] The lit row shows the Enter cap, and the field shows a Down cap while nothing is lit
- [x] While results load, our mark takes the end of the field and the old rows stay

## Badge

- [x] Solid, dot and ghost; ghost drops the fill and the padding so its dot lines up with text
- [x] 20 high, 8 at the sides, caption text
- [x] Grey uses the neutral fill
- **Ours:** a solid badge is the full hue with dark text. The reference mixes 15% of the hue into the page, which is a colour on a weaker version of itself

## Banner

- [x] The status colours the icon and nothing else; title and text use full ink
- [x] Filled status icons, the neutral one included
- [x] Actions trail the title; the inset is even
- [x] The row opens first, then the banner fades in and grows from 40%
- [x] Dismissed, the row closes and the banner shrinks to 60% inside it, so nothing under it jumps
- [x] A bar that spans the window slides down into its row and up out of it
- **Ours:** no high-contrast wash. It is a colour over a weaker version of itself

## Breadcrumb

- [x] One highlight glides along the whole trail, separators included
- [x] The current page is full ink at regular weight
- [x] Steps from the second on fold into a menu when the trail is too wide
- [x] A step longer than 160 ends in an ellipsis and shows its name in a tooltip
- [x] The fold opens when the pointer rests on it

## Button

- [x] Pressed, the surface shrinks by one point a side at any width
- [x] Four kinds, one primary per view
- [x] A shortcut can stand at the end as key caps
- [x] Loading keeps the label and turns our mark before it, in the room of the icon
- [x] A button that holds a menu open stays pressed
- [x] An icon sits closer to its edge than text does
- **Ours:** icons are filled, so they brighten on hover where the reference thickens a stroke
- **Ours:** no tertiary outline button

## Calendar

- [x] 32 point days, 0 between them, one highlight over every month on show
- [x] Today is semibold with a dot, picked days are solid, neither changes weight
- [x] Booked days are struck through
- [x] A half-picked range follows the pointer across months
- [x] The far end of a half-picked range is a solid cell that glides with the pointer
- [x] The band starts and ends at the middle of its cells, with small corners where a week ends
- [x] A new month slides in from the side it is on while the old one leaves
- [x] Escape before the second pick brings the old range back
- [x] Arrows, Page Up and Page Down move the day and turn the month
- **Ours:** a picked day is the brand blue, not black

## Card

- [x] Only cards that can be clicked light up, and the gaps light nothing
- [x] One highlight runs over rows and columns
- [x] The title gets heavier only when the card is chosen, with its width reserved
- [x] A cross can appear on hover to dismiss a card
- **Ours:** cards have a fill. The reference leaves them clear with hairlines between

## Carousel dots

- [x] 6 point dots 18 apart whose hit areas touch
- [x] The dot turns into a 24 point pill on the moderate spring, and the others slide to make room
- [x] A pill can fill up for pages that turn by themselves
- [x] One highlight glides between the dots

## Chat message

- [x] It arrives growing from the corner it belongs to: right for the reader, left for the reply
- [x] Older messages slide up when one is added
- [x] The reader's own stand in a bubble on the right, replies are plain text
- [x] Time, Copy, Fork and Rewind keep their room and fade in on hover, on both sides
- [x] A press in the reader's own writes it again where it stands, with the caret where the press landed; sending it rewinds to it
- [x] No wider than 80%
- [x] Files stand as square pictures over the bubble

## Checkbox

- [x] The box is 14 points
- [x] Checked, the box steps aside and the tick stands alone
- [x] The tick draws itself in 80 ms and goes in 40
- [x] The box brightens while its row is under the pointer
- [x] A third state for a box that stands for several

## Checkbox group

- [x] Neighbouring checked rows are one block
- [x] A row that joins two blocks is filled from both sides until they meet; unchecking plays it back
- [x] The label gets heavier with its width reserved
- [x] Rows stand 2 apart with no dead gap
- [x] Home and End go to the ends

## Code block

- [x] A header with a title and a copy button, no line under it
- [x] The copy icon turns into a tick that draws itself and stays two seconds
- [x] The copy button has a tooltip that says Copied
- [x] Line numbers in their own gutter
- [x] Long lines wrap when asked to, for output and logs
- [x] A header can be left out, and the button floats

## Colour picker

- [x] Plane, hue and opacity, and the four formats
- [x] Grey keeps its hue
- [x] Hue wraps round its ends, from the keys too
- [x] Shift takes ten steps
- [x] The palette's hues are offered under it
- [x] The names of the swatches share one gliding tooltip
- [x] The chosen swatch stands inside a ring with a gap

## Combobox

- [x] The field keeps the focus and Enter always has a row
- [x] The arrows go through the field on their way round
- [x] What was typed filters; closing brings the choice back
- [x] A row to add what is not there, always last
- [x] Chips fade in, and the rest slide to their new places
- [x] Backspace in the empty field takes the last chip off
- [x] Neighbouring checked rows merge and split

## Command menu

- [x] The field keeps the focus, the arrows go round, Enter runs the lit row
- [x] Leaving the list with the pointer keeps the lit row
- [x] Left and Right change the tab
- [x] The foot names what Enter does
- [x] The top edge stays still while rows filter down
- [x] The panel springs to the height of its rows
- [x] Suggested rows lead while nothing is typed

## Context menu

- [x] It opens 2 points from the pointer
- [x] Shift and F10 open it from the keyboard
- [x] What was clicked stays lit while the menu is open
- [x] Nothing else lights while it is open

## Data table

- [x] Search, filter, sort, choose, edit, hide columns, turn pages
- [x] Titles are quiet, data leads
- [x] One highlight glides along the titles too
- [x] Neighbouring chosen rows merge and split
- [x] One empty box rides the row highlight
- [x] Row keys: arrows move, X chooses, Shift and an arrow stretches the choice, Escape clears it
- [x] A bar with the count and your actions rises over the table while rows are chosen
- [x] A right click on a row opens its menu, and the row stays lit
- [x] Rows load as grey bars the size of real ones
- [x] Each filter shows as a chip that can be taken off
- [x] The sort arrow fades and grows in
- [x] The choice survives sorting, searching and turning the page
- [x] Rows can hold rows that open under them
- [x] Rows can be carried to another place
- [x] Columns can be moved, and pinned while the rest scrolls sideways
- [x] Saved views, and undo

## Date picker

- [x] It opens on the picked day with the focus there
- [x] A single pick stays 200 ms, so the fill is seen landing
- [x] Half a range never leaves the picker
- [x] Ready ranges beside the calendar
- [x] A list of times that opens on the time that is set
- [x] The parts of the field share one highlight

## Dialog

- [x] 360, 480 and 800 wide
- [x] It can hang from the top so its first line stays still
- [x] A cross in the corner, unless the content has its own way out
- [x] Escape and a click beside it close it
- [x] What opens inside it is one step higher

## Dropdown

- [x] The button stays pressed while the menu is open, and nothing else lights
- [x] In a menu the lit row is the focus, with no ring
- [x] Checked rows merge and split as picks join them
- [x] A search field at the top that the arrows leave alone
- [x] Rows take an icon, a shortcut, a group and a warning colour
- [x] A row can open a second menu beside it

## Field

- [x] Label, control, hint and error stand 4 to 6 apart, flush with the control
- [x] The error leads with its icon
- [x] The label stands beside the control for settings
- [x] A choice card: the whole block is the checkbox

## Input

- [x] 28 high, and lines up with a select beside it
- [x] It brightens under the pointer
- [x] While it is being fixed, an error lets go of its colour
- **Ours:** focus is the engine's ring from the keyboard; the reference darkens the hairline

## Input, copy

- [x] The whole row is the button
- [x] The icon turns into a tick that draws itself, and goes back after two seconds
- [x] The value is marked while the pointer is on the row

## Input group

- [x] One highlight glides between the fields
- [x] The name goes from grey to ink while its field is lit
- [x] An error opens its own line under its field

## Input, message

- [x] It grows from 2 lines to 8, then scrolls
- [x] Enter sends, Shift and Enter breaks the line
- [x] Send turns into stop while a reply comes in, and with text it queues
- [x] Files stand over the text and can be taken off
- [x] Up brings back the last message sent, Down goes forward again
- [x] A suggestion stands in the empty field, and Tab takes it
- [x] Suggestions under the field, walked with the arrows

## Key cap

- [x] 18 high with 4 point corners
- [x] A shortcut is written once and drawn as one cap per key
- [x] The same words bind the key

## Number field

- [x] Steps land on the grid counted from the minimum
- [x] Shift takes ten steps
- [x] Option takes a tenth of a step, when the field shows that many digits; Page Up and Page Down take ten; Home and End go to the ends
- [x] The two steppers share one highlight, and one at its end is off
- [x] Drag the label to scrub, a step every 4 points
- [x] The label brightens under the pointer
- [x] Typing is a draft until Enter

## Radio group

- [x] The fill travels from the old row to the new one
- [x] A 7 point dot in a 14 point ring, which pops in and goes quickly
- [x] The arrows move and pick at once, and go round
- [x] Home and End go to the ends

## Select

- [x] A pick holds the list for 300 ms, so the fill is seen moving
- [x] The tick draws itself in a slot that is always there
- [x] The fill travels to the picked row
- [x] As wide as its trigger

## Sidebar

- [x] Drag between 160 and 360; throw it at the edge to shut it
- [x] The `[` key opens and shuts it
- [x] It opens and shuts on the slow spring
- [x] Shut, it floats out over the page when the pointer rests on the edge
- [x] One highlight over all rows, and the fill travels
- [x] Rows can hold rows that open under them
- [x] No strip of icons: shut means gone

## Slider

- [x] The whole block is the control, and the line steps aside for the words
- [x] The line is taller and darker under the pointer
- [x] The value is semibold only while the slider is lit
- [x] A click on the value lets it be typed; Enter keeps it, Escape drops it
- [x] Under the pointer, a pale bar shows where a press would go
- [x] A press glides, a drag sticks to the pointer
- [x] Steps show as dots, which hide under the fill
- [x] A range with two thumbs that cannot cross

## Switch

- [x] 28 by 16, thumb 12, 2 from the edge
- [x] Under the pointer the thumb stretches by 2, toward the middle
- [x] Pressed, it is 3 wider and 3 lower
- [x] It can be dragged, past a dead zone of 2
- [x] On and under the pointer, the blue darkens by 8%

## Table

- [x] One highlight behind the whole table, and the lines beside it step aside
- [x] Text in the lit row goes from grey to ink
- [x] Titles are semibold
- [x] Figures on the right in one width

## Table of contents

- [x] Bars 2 high, 16, 12 and 6 long, the current one in full ink
- [x] It opens after the pointer rests 100 ms, and closes 150 after it leaves
- [x] It opens round the row under the pointer, and grows out of the bars
- [x] The mark glides along the bars and stretches over the ones it passes
- [x] Rows 24 high, levels 12 in, the current one semibold

## Tabs

- [x] The fill travels, the hover glides and never crosses the chosen tab
- [x] A look where only the chosen tab shows its label and the others are icons
- [x] The label gets heavier with its width reserved

## Text area

- [x] It starts on the same line as an input
- [x] It grows to its most lines, then scrolls

## Thinking indicator

- [x] A ring turns into a figure eight and back, over 6 seconds
- [x] The next word rises from under the line while the old one leaves at the top
- [x] The widest word reserves the width
- [x] Light runs along the word

## Thinking steps

- [x] Room opens for a step first, then its words fade in
- [x] The header folds it all away, and the chevron turns
- [x] Light runs along the label of the step at work
- [x] A thin line joins the steps
- [x] Sources arrive one after the other
- [x] A failed step says so in red and in words

## Toolbar

- [x] One highlight, 2 between the tools, a pressed tool takes no part
- [x] One bubble glides from tool to tool and changes its width
- [x] Left and Right walk it, past what is off
- [x] Home and End go to the ends
- [x] Lines between groups

## Tooltip

- [x] It waits 200 ms
- [x] It slides 4 points
- [x] Neighbours share one bubble that glides
- [x] A shortcut can stand in it, at the same height
- **Ours:** glass, where the reference inverts it

## Queued messages

- [x] Cards 38 high; the ones behind are 12 higher and 5% smaller each
- [x] The pile opens under the pointer
- [x] A message that lands out of sight makes the pile recoil
- [x] The count stands beside the pile
- [x] Drag to reorder
- [x] The card in hand is lifted
- [x] Edit and remove appear on hover with a shared tooltip

## App sidebar

- [x] Search and the New row lead the list on the same two axes
- [x] Their key caps wait until the pointer comes
- [x] The person's row stands at the foot

## Settings dialog

- [x] A list of sections beside a panel that scrolls, at a fixed height
- [x] Name and words on the left, control on the right
- [x] Selects there have no fill of their own
