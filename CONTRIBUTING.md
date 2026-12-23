# Contributing

Open an issue before a large change, so the direction is agreed before the work starts.

## Set up

Install [Blood](https://blood-lang.org/) 0.0.19. The tools need Python 3 and nothing else.

```bash
sh tools/check.sh
```

runs every check: the types, lint, the drift scans, the lock and the tests. It takes about two minutes
and has to pass before a change is merged. The tests have a limit of 30 seconds each, so give them the
machine to themselves.

## Add a part

1. Write it in the folder of its family in `ichor/`. Build it from the parts that are there: one card,
   one highlight, one sign for loading.
2. Mark every helper `priv`. Blood 0.0.19 treats an unmarked function as public.
3. Name its states first, then give it a page: add it to `Part` in `gallery/catalog.blood` with its icon,
   states and advice, draw it in `gallery/live.blood`, and draw each state in `gallery/states.blood`. A
   test fails while a page misses one of these.
4. Test what a reader sees through `Rig`, in `gallery/gallery_tests.blood`.
5. Look at it, dark and light: `./ichor-gallery --shots DIR` writes every page as a PNG into a folder
   that exists, without opening a window.

## Rules that hold

- A control differs from what it stands on by its fill, never by an outline alone.
- A button hugs its label.
- Colour goes on a mark over a neutral fill, never on a weaker version of itself.
- Values come from the scales. If one is missing, talk about the scale, not about the part.

[docs/foundations.md](docs/foundations.md) has the rest.

## Licence

What you contribute is under the [Apache License 2.0](LICENSE).
