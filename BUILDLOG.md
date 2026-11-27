# Build log for the 27 November 2026 edition

## The session

The build ran in a clean session opened for this edition alone, after the competition opened at 00:00 UTC on 27 November 2026. The kit was claimed and downloaded first, the requirements were read, and the entry fee was checked: null, no fee, so the build could proceed. The repository was created empty on GitHub before the build, and the local folder was created empty, initialised with git, and then initialised with the kit before any file was written, so the anchor line from the kit sits in the transcript ahead of the first write.

## The anchor

The kit's init printed its anchor line for drand round 34332392, and the root commit holds only the freshness file for that round. A second commit added the MIT licence. Every file after that sits on top of the beacon root, and the root was never rewritten. The wallet named in the freshness file is the account's own Solana wallet, and the owner file added in the first content commit holds the same address.

## Research

Research ran as web searches across the day's wires, and the desk worked from the results in the session's own words. Thirty-six stories were selected from a larger candidate list, with the date of each checked before it was admitted. Three candidates were strong but belonged to other days — the Sudan strikes of the 25th, the grain ships of the 26th, the Aden advance of the 25th — and they were set aside for the footer instead of the page. The final list covers seven regions, with the heaviest coverage in Asia-Pacific at nine stories and the thinnest in Latin America and Oceania at one each.

## Data first

sources.json was written before any drawing code, in six appends, because the page is drawn from the data and the data had to be settled first. Each story carries its number, tier, headline, summary, hour, certainty label, region, country, place, pin coordinates, colour, facts, outlets, source links, numbers, desk notes, and watch-next line. Two corrections were made while writing it: the United Nations hunger story was first given Guinea-Bissau as its country by mistake, and was corrected to the United Nations with its own palette colour; and three brief headlines were rewritten so the country or place name appears in the headline itself, which the briefs renderer needs in order to colour it.

## The renderer

render.py was written from scratch in four parts: setup and fonts with the landmass dataset, the thirteen scene drawers, the layout bands, and the map, briefs, footer, audit, and main entry. The landmass dataset is hand-written lon/lat polygons, twenty-two of them with 410 points, and it is the largest single block of the file. The layout constants are fixed at the top of the layout section, so the whole vertical plan can be read in one place. The audit function checks story counts, tiers, certainty labels, pins, strips, the date check, and the region counts before any pixel is drawn, and the renderer refuses to run if the audit fails.

## First render and its fixes

The first render passed the audit with no issues and produced a 212,460-byte image, but the visual check found four real problems. Feature headlines wrapped to three lines and crossed their summaries. Grid headlines did the same. The UTC strip's second lines were hidden behind the numbers strip. The numbers strip labels were cut off mid-word. The footer ran past the right edge. Each problem was fixed in the data or the renderer, not by shrinking type: feature headlines were shortened, feature summaries were cut to two lines, six grid headlines were shortened, the grid headline size was dropped from 11 to 10 points, every UTC stamp was shortened to a single line, all six numbers labels were shortened, and the footer now prints the excluded stories in short form. Spain's legend colour was also changed, from a red close to the pin colour to magenta pink, after the first render showed the legend entry reading as two reds.

## Second render and its fixes

The second render fixed the strips and the footer, but the crop checks found two headlines still wrapping to three lines: the first feature and the fifth grid item. Both were shortened again, and a third render confirmed them clean. The 300-pixel check was run on the same render: the structure reads clearly at that size, the briefs sit at the edge of legibility, and the decision was recorded to keep the briefs at 11 points rather than shrink them further.

## Determinism

The renderer was run twice in a row with no changes between runs, and both outputs hashed to the same value, which also matched the entry.png already in the repository. The image is deterministic because the renderer sets no random seed, draws no timestamps, and writes the PNG with the same settings each time.

## The grader contract

The grader contract was tested in three ways. First, the repository was copied to a read-only temporary folder and main.py was run there with MAKEFUN_OUTPUT_DIR set to a separate writable folder, using python3 -P -s, and it exited zero with the same output hash. Second, the same run was repeated in a clean virtual environment without Pillow, and it exited zero again, because main.py imports only the standard library. Third, main.py's imports were checked by parsing the file, and they are os, shutil, and sys only. The entry image was also checked independently by verify.py, which reads the PNG header and walks its chunks to confirm the file is complete.

## The checker

verify.py was written after the renderer and does not import it. It re-reads sources.json, checks the story counts, the tier numbering, the certainty labels, the pins, the strips, the date check, the region counts, the file inventory, the image size and dimensions and chunk checksums, and the standard-library rule for main.py. It passed on the final render with no problems.

## main.py revisions

main.py was written in a first version that finds entry.png by preferring MAKEFUN_BOT_DIR, then the folder of main.py, then the working directory, and copies it to MAKEFUN_OUTPUT_DIR. A second version followed, after the grader contract test, tightening the fallback order and the error message when the image is missing. Both versions import only the standard library, and the change is a real edit, not a reformat.

## What remains before submit

The documentation package was written after the image was settled: the research record, the design notes, the outlet notes, the timeline, the gazetteer, this log, the edition record, the dossier index, the thirteen story dossiers, the press note, and the background briefings. The README follows the template from the requirements, with the three badges and the referral code fetched from the account. The repository About still needs setting, with the description, homepage, and topics from the requirements, and the referral code for it is recorded in the README.

## Per-file build notes

sources.json was written first, in six appends, and validated with the standard library's JSON reader after every append.
The validation caught one mistake, the United Nations story's country, and it was fixed before any drawing began.
render.py was written in four appends, and each append was checked for syntax by compiling the file before the next append was written.
The first render ran the audit with no issues, which meant the data was sound and the layout constants were consistent.
verify.py was written after the renderer, and it was run against the final image with a pass on the first run.
main.py was written in one version and edited in a second, after the grader contract test, to add the size check on the copied file.
README.md was written from the template in the requirements, with the three badges, the referral code, and a description in the desk's own words.
The thirteen illustrated dossiers were written next, one per file, each in the same shape.
The twenty-three brief dossiers followed, each in the same shape but shorter.
The six background briefings were written last, with the context file, after the page was settled and the research was complete.

## Test log

The audit in render.py ran with no issues on every render after the first.
The first visual check found four problems: feature headlines crossing summaries, grid headlines crossing summaries, UTC second lines hidden, numbers labels cut.
The second visual check found two more: the first feature headline and the fifth grid headline still wrapping to three lines.
The third visual check found no problems, and the page was accepted.
The 300-pixel check was run on the third render, and the briefs were judged to sit at the edge of legibility, which was recorded rather than fixed by shrinking anything.
The determinism check ran two renders with no changes between them, and both hashes matched the entry image.
The grader contract check ran main.py in a read-only copy of the repository, with the output directory set elsewhere, under python3 -P -s, and it exited zero with the same hash.
The clean-environment check ran main.py in a virtual environment without Pillow, and it exited zero.
The import check parsed main.py and found only os, shutil, and sys.
The independent check in verify.py passed with no problems on the final image.

## Decisions recorded

The decision to keep 36 stories and 11-point briefs, rather than cut to fewer stories for larger type, was made after the 300-pixel check and recorded in the design notes.
The decision to date the Cairo fire by its confirmation on the 27th, and to state the crash date in the research record, was made during research and recorded there.
The decision to change Spain's palette colour was made after the first render and recorded in the design notes and the map log.
The decision to write dossiers for the briefs as well as the illustrated stories was made during the documentation phase, to strengthen the evidence behind the page.
The decision to keep the README to the template's structure, with extra sections below the footer line, was made when the README was written.
