# Changelog

## 0.4.0

- Add macOS builds (Apple Silicon, requires macOS 26; Intel, macOS 12 and later, CI-tested only) as ad-hoc signed, un-notarized DMGs. Playback uses AudioToolbox; updates check the release page and open it instead of installing. Move every platform to LilyPond 2.26.0.
- Add a Traditional/Simplified Chinese interface that switches in place without losing the score, selection or undo history, follows the system language on first run, and keeps user-entered text unconverted.
- Rebuild the workspace: toolbar with a playback transport, always-visible score bar (key, meter, tempo, pickup, parts), note bar, selection inspector, status bar with problem navigation, a start page with templates and examples, a first-run guide, and a searchable shortcut reference (F1). Add a light/dark theme generated from one set of design tokens.
- Add a searchable symbol palette over a single catalog (190 symbols, 166 listed by default): search by Chinese, pinyin or English; instrument filters; favourites (Alt/Option+1…9), recents, continuous apply, previews and usage text, and a stated reason when a symbol is unavailable.
- Add notation: dynamics pppp–ffff and sf/fz/sfz/sfzz/fp/sfp/sfpp/rf/rfz, hairpins, ornaments, tremolo strokes, arpeggios, pedal, tempo/expression marks and free text above a note, and erhu, guzheng, pipa, dizi, zhongruan, hulusi and yangqin marks. 23 low-confidence folk marks stay hidden until a teacher confirms their printed form.
- Add project file version 2 with a pickup bar, up to four braced parts with per-part lyrics, repeats, up to four endings plus a final ending, D.C./D.S./Segno/To Coda/Coda/Fine, and rules that refuse impossible combinations with a located message. Version 1 files open and upgrade on save; version 2 files cannot be opened by 0.3.x.
- Make rhythm edits local: changing, deleting, inserting or pasting notes never moves a later bar line (rests fill or give way; refusals name the bar and beat and offer fit, overwrite or shift choices). Fill and clear keep bar lines, repeats, endings and jumps.
- Build structures one sign at a time in any order, endings included: an unfinished structure is marked "尚未完成：還需要…" on its bar and in the problem list with a one-click add where unambiguous (offered only when it creates no new problem), a contradictory combination is applied and listed as a problem rather than refused, and either may be printed as a draft after confirmation (asked for PDF export, MIDI export and Open PDF; the page carries a boxed 草稿 mark with the reason and 草稿 in each foot; playback goes straight through). A lone repeat end repeats from the start, a lone first ending is labelled "1.", and D.C. al Coda works. A second Coda sign beside the automatic one, or a print-only twin beside a working jump sign, is refused with the reason. Set a pickup on an empty score; on written music always ask first, showing what each way (trimming/padding leading rests, re-barring) changes (also on meter change unless only the bar lines are redrawn). List what an edit would remove before doing it; a dot applies to one note; pasting whole bars asks replace or insert. Up/Down, the octave buttons, the dot and accidentals change the selected note in every mode (in fill mode, the note just typed); with nothing to act on they arm the next note once, shown in the status hint. 「新建」 opens the same blank score as the start page (8 bars, 1=D, ♩=72, fill mode).
- Play repeats, endings and jumps in score order from any selected bar, with the canvas following the music (`playmap`). Preview sound is generated directly from the score (`preview_midi.py`) so it starts at once and plays as the exported MIDI does (compared on every run in `tests/test_preview_equivalence.py`); if the preview cannot be built, Play falls back to the engine and the status bar says why; exported MIDI still comes from LilyPond; repeats inside a D.C./D.S. return pass are played again. Grace notes longer than the note before them, and an 8va/8vb start right after an after-grace across a repeat, ending or jump sign, are refused with a located message.
- Print: one header line (`1=♭B 2/4 中速 ♩=72（37弦）`: key, metre, tempo words, metronome, tuning), no LilyPond footer, small open-string 0, technique words follow the print setting, long titles and composer lines wrap, D.S./D.C./Fine texts above the staff. With automatic bars per line the lines are planned to about equal width and the coda starts a new line. Search offers "加上文字" for tempo/expression words and for queries with no match; 定弦 suggestions follow the key, and 空弦 0 on a pitch that is not an open string is applied with a reminder.
- Share engraving decisions between canvas and export (`engraving.py`): accidentals, beam groups, whole-bar rests, aligned parts, natural-width last line, volta shapes, jump texts; tune the print for dynamics, tempo and fingering placement. Open-string fingering now prints 0.
- Fix the default tempo (a score without an explicit tempo plays at 84 BPM instead of 60 on LilyPond 2.26) and three data-loss paths (stale legacy drafts, unreadable saves, deleted recovery files); keep titles, composers, part names and lyrics literal through the converter. Messages: the unsaved-changes question names the file, a missing file is reported in a sentence, a whole-bar rest is called 全休止符.
- Document the release as 0.4.0: README, user guide, release notes and development notes describe the new workspace, platforms and limits. Not done: mid-piece key/meter change, unmetered bars, parts that enter mid-piece, photo recognition, performance of ornaments/slides/rit. in playback.

## 0.3.1

- Keep score settings visible and group note and measure tools in a dedicated side panel.
- Expose insert, edit, and fill modes as direct controls, with separate dynamics/articulations, connections/repeats, and grace/erhu buttons.
- Remove advanced-source editing and text-source open/export actions from the user interface; retain PDF, MIDI, and print workflows.
- Accept legacy source projects only when their source exactly matches the saved visual score; reject differing source content and unsupported MusicXML without replacing the current project or overwriting the original file.
- Archive incompatible recovery data before reuse, preserve it if backup fails, and finish startup recovery before opening a file from Windows. Lock the always-visible score settings during imports.
- Back up legacy recovery files that cannot be loaded visually; protect the original and suspend automatic recovery writes if backup or reading fails.
- Refresh the visual-only user guide and add focused official-source research on grouped notation controls.

## 0.3.0

- Default to a single readable, editable score surface; collapse title, composer, key, meter, and tempo into expandable score settings.
- Temporarily remove photo recognition, original-image comparison, Audiveris launch, and recognized-MusicXML export from the user interface; retain backend code and ordinary MusicXML import.
- Generate PDF only when print preview or PDF output is requested; export PDF after preparing the latest score, and prepare MIDI playback independently without generating a PDF. F5 now opens print preview.
- Select entire measures from their number or blank area; add insert-before/after/end and multi-measure insertion, clear, delete, and duplicate actions.
- Distinguish clearing measures to rests from removing their duration and shifting later measures earlier.
- Add a fill-measure mode that consumes available rests without moving later measures or overwriting existing pitched notes; report insufficient space.
- Preserve undo/redo and selection for measure operations, and remove affected slur, tie, and repeat relationships with a visible notice.
- Add Insert, Ctrl+Insert, Ctrl+B, and Ctrl+Delete measure shortcuts, and document the difference between editable notation and read-only LilyPond PDF output.
- Add duration-preserving triplet split/merge, crescendo/decrescendo ranges, visual before/after grace-note settings, a natural option, ppp/fff, and additional common articulations. Distinguish slurs, same-pitch ties, fermatas, and duration dashes.
- Organize notation controls into three tabs and add quick notation actions; compact the toolbars and display the running version in the title and permanent status bar.
- Load Qt PDF previews from an owned memory buffer so Windows can release and clean up output files when previews change.
- Extend official-source research and document common-notation support, measure workflows, and changes from 0.2.1 to 0.3.0.

## 0.2.1

- 首個整合新版小節工作區、二胡記號與程式內更新的發布版本，包含下列 0.2.0／0.1.3 變更。
- 修正 Windows CI 對無主控台 GUI 程式結束狀態的判定，等待實際程序結束，保留升級後診斷。
- 0.1.3／0.2.0 未完成發布關卡，因此不提供這兩版安裝包；舊版使用者直接升級至 0.2.1。

## 0.2.0（整合版，未發布安裝包）

- Replace the card-based editor with a measure-based score view, compact workspace controls, score zoom, bar navigation, and focused editing, preview, and photo-review views.
- Add explicit insert/edit modes, before/after/end insertion, multi-selection, measure selection, copy/cut/paste/duplicate, and selection-aware undo/redo.
- Apply property edits directly while preserving other mixed values; add EOP-style numeric entry, Space mode switching, Q/W/E/R/A/S durations, and Enter playback.
- Add visual erhu fingering, bowing, slides, dynamics, articulations, slurs, same-pitch ties, and complete-measure repeats with notation checks.
- Add A4/Letter paper settings, score sizes 16–30, and automatic or 1–8 measures per line.
- Keep editing available during PDF rendering, render changed scores before playback, and add photo zoom and a separate diagnostics tab.
- Add advanced-source snippets for pickups, tuplets, grace notes, slurs, repeats, line breaks, and additional parts; these remain source-editing workflows.
- Refresh the Traditional Chinese README and user guide; generate readable offline HTML with semantic lists, tables, and code blocks without third-party runtime dependencies.

## 0.1.3（更新功能開發版，未發布安裝包）

- Add in-app stable-release checks, cancellable downloads, size/SHA-256 verification, and updates to the existing Windows installation scope and directory.
- Prompt for unsaved music before applying an update; restart the app when installation finishes.
- Add upgrade preservation tests for custom Unicode paths, projects and settings.
- Run Linux and Windows checks in parallel; build full release packages on tags or manual dispatch, and cancel superseded branch checks.

## 0.1.2

- Retry low-resolution staff images once using Audiveris' measured interline spacing, with bounded scaling and no changes to the original image.
- Show actionable Chinese recognition errors and retain full diagnostics with a copy button.
- Coalesce photo-preview adjustments and render a reduced preview while retaining full resolution for recognition.
- Make editing controls scrollable on small displays and hide the navigation sidebar when the window is narrow.
- Add six regression tests for adaptive recognition, cancellation, retry limits, and image-size bounds.

## 0.1.1

- Add per-user / all-users installation choices with correct elevation and installation directories.
- Reject protected destinations before copying files in per-user mode; guide users to the writable default.
- Enable UTF-8 paths in the Audiveris launcher manifest so Java can load from Chinese installation directories.
- Verify both installer modes and complete OMR from an installed Chinese path in Windows CI.
- Windows 10 now requires version 1903 or newer for per-process UTF-8 path support.

## 0.1.0

- Initial Traditional Chinese Windows desktop editor.
- Visual monophonic editing, advanced jianpu-ly source, PDF/MIDI output.
- Offline Audiveris photo recognition with preparation and review.
- MusicXML/MXL import, project persistence and recovery.
- Bundled Windows installer/portable build, checksum verification and CI.
