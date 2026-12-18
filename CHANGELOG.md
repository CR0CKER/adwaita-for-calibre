# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.3.4] - 2026-12-19

### Fixed

- Scroll bars are GNOME's thin overlay bars again on calibre 9.20 and later. calibre 9.20 ships
  Qt 6.12, which no longer draws the fading scroll bars the plugin relied on, so they had turned
  into wide grey bars that took space beside the content. The plugin now draws them itself, as
  libadwaita does: a thin pill over the content that widens when the pointer is on it and fades
  out two seconds after scrolling stops.
- With the integrated title bar, the close button is a round 24 px circle, as in GNOME. It was
  3 px taller than wide, so it was drawn as an oval.
- The search field in the header bar is as tall as the view switcher beside it (it was drawn
  6 px shorter), and its focus ring lies on the field without a gap.
- Preferences pages no longer cut off their right-hand side. With the plugin's font, six pages
  (Look & feel, Behavior, Searching, Output options, Metadata plugboards, Metadata download)
  were wider than the dialog; it now grows to fit the page, up to the width of the screen.

### Changed

- The view switcher's highlight slides to the chosen view instead of jumping, unless calibre's
  *Disable animations* is on.

## [0.3.3] - 2026-12-05

### Fixed

- With the integrated title bar, the window now has libadwaita's edge hairlines, as GNOME apps
  do: a faint light outline just inside the edge and a faint dark ring just outside it, in light
  and dark mode. Maximized windows have neither, as in GNOME.

## [0.3.2] - 2026-11-29

### Fixed

- The cover grid's scroll bar was invisible in light mode: calibre gives the grid its own dark
  grey background colour, which the plugin painted over in white, and the overlay scroll bar
  picks its colour from calibre's value, so it was drawn white on white. The grid now carries the
  plugin's colours, and its scroll bar shows while scrolling. Text under the covers (calibre's
  *Show titles under covers*) had the same cause and is now dark on the light grid. A cover grid
  background texture you chose in calibre is left as it is.

## [0.3.1] - 2026-11-25

### Changed

- The cover in the book details panel no longer zooms in when you select a book or change its
  cover; it appears at full size, as artwork does in GNOME apps. calibre's other animations
  are unchanged.
- The book details text's scroll bar sits at the pane's edge, as in the tag browser, instead of
  18 px in from it.

### Fixed

- Local builds (`scripts/build.sh`) no longer pack the type checker's cache folder into the zip,
  and the build now fails if a hidden or cache file would ship. Release zips were not affected:
  they are built from a fresh checkout.

## [0.3.0] - 2026-11-20

### Added

- The status bar is hidden by default, as in other GNOME apps (this replaces the separate
  *Hide Statusbar* plugin by Bennett Kanuka). Preferences → Interface → *Show status bar* (in
  the ☰ menu and on calibre's Preferences button) or Ctrl+Shift+S, the old plugin's shortcut
  (changeable in Preferences → Shortcuts), shows it again and is remembered. While it is
  hidden, running jobs show as libadwaita's spinner in the header bar, before the book-details
  toggle; clicking it opens the Jobs list. The spinner is ported from libadwaita (continuous
  motion, a faint track), not calibre's, whose arc pauses and then swings round in jumps.
- Actions that don't fit in the header bar go into a ⋯ button right after the last one that
  does. Before, they disappeared behind calibre's overflow button, which drew nothing, so with
  calibre's default toolbar up to 13 actions (Preferences and Remove books among them) could
  not be reached from the header.

### Changed

- On its first run the plugin switches calibre's toolbar to Small icons without text and turns
  off text on the search-bar buttons, once, so the header bar is GNOME's size; calibre's
  defaults (Medium icons with text) made it 96 px tall with three actions visible. Your previous
  settings are remembered: Customize plugin → *Restore calibre's look* puts them back, and the
  plugin does not change them again.
- calibre's sweep across the toolbar when a device connects is off: it was drawn 16 px off the
  toolbar with the integrated title bar.

### Fixed

- The icon set's AI icon is an AI sparkle drawn in GNOME's symbolic style; it was the same star
  as the rating icon.
- With the integrated title bar, empty parts of calibre's optional menu bar move the window,
  like the header bar.
- calibre's optional bottom toolbar keeps its first button clear of the window's rounded corner.

## [0.2.1] - 2026-11-19

### Fixed

- The scroll shadows in the tag browser and book details run edge to edge across the pane and
  start right under the header bar, instead of stopping at the content's padding. Beside a
  side-by-side cover they still stop at the text.

## [0.2.0] - 2026-11-19

### Changed

- Edit metadata: one surface (calibre's scroll area no longer paints a darker panel inside a
  lighter frame); the fields start right under the cover actions instead of floating to the
  middle; *Languages* ends where the other fields do; the per-row buttons (clear, list, swap,
  copy) are dimmed until hovered or focused; the sort fields lose their green/red outline and
  show their state as a green check or amber warning icon.
- The status bar's Layout button is hidden: the header bar's toggles replace it, and its popup
  (Quickview, search bar, wide/narrow layout) opens from the ☰ main menu, *Layout…*, dropping
  from the top right.
- Edit metadata: padding inside the formats list and the comments editor (and its HTML source
  view).
- Edit metadata: no lines between the cover, form and comments columns (the splitters stay
  draggable).

## [0.1.0] - 2026-11-19

First release.

### Added

- libadwaita light and dark palettes that follow GNOME's colour scheme and accent colour live;
  the GNOME interface font when calibre has no font set.
- Adwaita stylesheet: buttons, entries, combo and spin boxes, check boxes, radio buttons, tabs,
  item views, headers, group boxes as cards, progress bars, sliders, tooltips; menus and popovers
  with libadwaita's outline and shadow; overlay scroll bars that fade out.
- One header bar: toolbar and search row merged; centred search with Virtual library and saved
  searches; List / Grid / Bookshelf view switcher; ☰ main menu; split buttons as AdwSplitButton;
  16 px "Small" toolbar icons; Preferences can be removed from the toolbar; sidebar toggles at
  both ends of the header bar for the tag browser and book details, which slide in and out; a
  cover-browser toggle beside the view switcher; the cover browser has 12 px of padding at the top.
- Pane | content | pane layout: tag browser and book details in the book area's colour, set off by
  hairline dividers instead of splitter grips; hidden panes take no space.
- Tag browser: rounded rows, 16 px expanders, readable hover text, action-bar Configure / Find.
- Raised-bar shadows under the header bar and above the status bar while content is scrolled; the
  book description in the details pane scrolls under a shade below the cover.
- Status bar with just the book count and selection; Layout popup as a popover.
- Book covers as libadwaita cards in the grid and the details pane (the details cover always
  keeps room for its shadow); flat Adwaita bookshelf view.
- Edit metadata: 20 px format buttons, cover and formats list as cards, single-border comments
  editor, GNOME success/error colours on the sort fields, icon/label spacing.
- Optional Adwaita symbolic icon set (186 icons, light and dark), installed and restored from the
  plugin's Customize dialog; nine symbols GNOME lacks are drawn in its style.
- Optional integrated title bar on X11/XWayland (frameless window, cached painted shadow,
  anti-aliased corners, `_GTK_FRAME_EXTENTS`, GNOME window buttons per `button-layout`).
- E-book viewer: Adwaita palettes and its "System" reading colour scheme (on by default).
- Dependabot configuration for the CI actions and the dev tooling (audit M2).
- **Restore calibre's look** button in the plugin's Customize dialog: puts back the previous icons,
  calibre's own colours and the viewer's colour scheme before an uninstall (audit M4).
- `scripts/smoke.sh`: a local behavioural smoke gate for the Qt layer (audit M3).
- A startup warning when calibre is newer than the release the plugin was tested with (audit L5).
- Release workflow: a version tag builds the zip, attests its provenance and drafts the release
  (audit L9).

### Changed

- Minimum calibre version is 9.0: the plugin uses calibre 9 internals (audit L1).
- Ruff now also runs its security (`S`) and blind-except (`BLE`) rules; the deliberate safety-net
  handlers are marked, the one silent handler logs (audit L2, L3).
- The pure modules are fully typed and checked with `mypy --strict`; ruff and mypy are hash-locked
  (audit L8).

### Fixed

- `LICENSE` was a short stub naming another project; it is now the full GPL-3.0 text, which
  GitHub also recognises (audit L10).
- The e-book viewer's settings are only changed while no viewer is open; an open viewer used to
  write its old settings back on exit (audit L4).
- The integrated title bar's X11 connection is closed when calibre quits, and X11 calls after
  that are skipped instead of reaching libX11 with a null display (audit L6).

[Unreleased]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.3.4...HEAD
[0.3.4]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/CR0CKER/adwaita-for-calibre/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/CR0CKER/adwaita-for-calibre/releases/tag/v0.1.0
