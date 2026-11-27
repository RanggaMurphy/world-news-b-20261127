# Design notes for the 27 November 2026 page

## The idea of the page

The page is a newspaper front page, not a poster. A reader should be able to tell, in one glance, what the day was about, and then read downwards from the most important story to the least. That is why the page is built as a stack: a masthead that names the project, a dateline that names the day, a region strip that maps the coverage, two strips that give the day's hours and numbers, three tiers of stories in strict order of importance, a map that puts the thirteen biggest stories on the earth, twenty-three briefs for everything else, and a date check that closes the page by vouching for it.

## The vertical plan

The canvas is 1024 by 1024 pixels with a 28-pixel margin on each side, so the working width is 968 pixels. The masthead ribbon takes the top 44 pixels. The dateline and its subline take the next 48. The region strip takes 26. The UTC strip takes 60. The numbers strip takes 30. The three features take 148. The ten grid items take 220 in two rows of five. The map and its legend take 160. The briefs take 180. The date-check footer takes 36, with a small gap between each band. Nothing overlaps, and every band is drawn from the same constants in render.py, so moving one band moves everything below it by the same amount.

## Masthead and dateline

The masthead is a solid black ribbon with the paper's name in white serif bold. Black was chosen because it reads as a newspaper, not a website, and because it anchors the whole page: every other band is light, so the eye starts at the top and stays there. The dateline beneath it is set large in serif bold, because the date is the point of the edition — the whole competition is about one day. The subline under the date states the counts, 36 stories and 7 regions, so a reader knows the scale before reading a single story.

## Region strip

Seven chips carry the region counts: Europe 6, Middle East 7, North America 5, Asia-Pacific 9, Africa 7, Latin America 1, Oceania 1. Each chip has its own colour, and the same colours are not reused for the country palette, so the two colour systems never collide. The strip is the page's table of contents: it tells a reader where the day happened before any headline does. Latin America and Oceania have one story each, and the strip says so honestly rather than hiding the thin coverage.

## The two strips

The UTC strip holds eight stamps, one line each, with the hour in dark red bold and the event in black. Eight stamps were chosen because the day's news genuinely spread across the clock, from Tokyo inflation at 00:30 to the SpaceX approval at 20:00. Each stamp is short enough to fit on one line, so the strip reads as a timeline rather than a paragraph. The numbers strip holds six figures in a dark band: 155 drones, a 45 billion euro loan left undecided, more than 800,000 customers without power, 12,021 Ebola cases, Brent crude at 97.71 dollars, and 31 killed in Cairo. The figures were picked to span the day's themes — war, money, weather, disease, energy, disaster — rather than six figures from one story.

## The three tiers

Tier one is three features, each a third of the width, with a drawn scene at the top, a red numbered badge, a headline in serif bold, a two-line summary, and a line that names the country and place beside a certainty chip. Tier two is ten grid items in two rows of five, each with a smaller scene, a red badge, a headline, a short summary, and a certainty chip. Tier three is twenty-three briefs in two columns, one line each, with a red number and the country or place name picked out in its own colour. The numbering runs straight through, 1 to 36, so a reader can follow a story from the map legend to its place on the page without guessing.

## Typography

Serif bold carries the masthead, the dateline, and the three feature headlines, because serif is the voice of a newspaper. Sans carries everything else, because it stays legible at small sizes. Feature headlines are 14 points, grid headlines 10 points bold, grid summaries 9 points, briefs 11 points. The briefs are set at 11 points deliberately: on a page this dense, 11 points is the largest size that still fits twenty-three one-line briefs, and the rule for this edition was that the briefs would not be shrunk to make room for more stories. If the page had needed more room, stories would have been cut, not the type.

## Colour

The paper is cream, not white, because cream reads as newsprint and softens the black masthead. The sea on the map is a pale blue and the land a warm tan, so the red pins stand out without shouting. Certainty labels have their own colours: green for CONFIRMED, blue for OFFICIAL, ochre for REPORTED, red for CLAIM. Each country has one colour, used for its name in the legend and for its name in the briefs, and no two countries share one. Spain's colour was changed during the build from a red close to the pin colour to a magenta pink, after the first render showed the legend entry reading as two reds side by side.

## The map

The map is drawn from a hand-written landmass dataset in render.py: twenty-two polygons with 410 points, covering North America, Greenland, South America, Africa, Eurasia, the British Isles, Ireland, Iceland, Japan, the Indonesian islands, the Philippines, Sri Lanka, Taiwan, Madagascar, Australia, New Zealand, Cuba, and a sliver of Antarctica. The projection is equirectangular over longitude -180 to 180 and latitude 80 to -55, drawn into a 440 by 160 pixel box, which keeps the horizontal and vertical scales close enough that the continents keep their true shapes. Every pin sits on the true longitude and latitude of its story. Where pins cluster — Brussels, Stockholm, Madrid, and Zaporizhzhia in Europe, and Gaza, Cairo, Kuwait, and Jazan in the Middle East — the number label is offset with a thin leader line back to the true dot, so no number covers another and no dot moves from its real place. The legend sits to the right of the map, near the middle of the section, with the note about the numbering above the list. Each legend entry reads number, country, then city, with the country in its own colour and the city in black.

## The drawn scenes

Thirteen scenes are drawn by the renderer, one for each illustrated story, in a flat vector style: a parliament building with flags for the Brussels summit, a tanker on a blue sea for the Gulf, a podium with microphones for the diplomacy story, drones against a night sky for the overnight barrage, city blocks with smoke for Gaza, a drone and a blast for Kuwait, a rising chart for the Chinese market, a ballot box for New Zealand, a stadium for the football, a medical cross for Ebola, a flame and a truck for the Cairo fire, a combat vehicle for the BAE order, and flags with ballot boxes for the Spanish vote. They are simple on purpose: at the size they are drawn, detail would turn to noise, and a simple shape reads faster than a busy one.

## Readability at 300 pixels

The page was shrunk to 300 pixels wide and read. The masthead, the date, the strips, the feature headlines, the map, and the legend stay readable at that size. The briefs, at 11 points, are the smallest type on the page, and at 300 pixels they sit at the edge of legibility — the lines are distinct, the red numbers and coloured country names are visible, and a reader can follow the structure, but individual words need a closer look. That is the honest limit of a 36-story page at this size, and it is why the briefs were kept at 11 points rather than pushed smaller: shrinking them further would have bought nothing at 300 pixels and cost readability at full size.

## Revisions made during the build

The first render showed four problems, and each was fixed with a real change. Feature headlines wrapped to three lines and crossed their summaries, so the headlines were shortened and the feature summaries were cut to two lines. Grid headlines did the same, so six grid headlines were shortened and the grid headline size was dropped from 11 to 10 points. The UTC strip's second lines were hidden behind the numbers strip, so every UTC stamp was shortened to a single line. The numbers strip labels were cut off mid-word, so all six labels were shortened. The footer ran past the right edge, so the excluded stories are now printed in a short form. Spain's legend colour was changed after the first render. Each fix was checked with a fresh render, and the final image was rendered twice to confirm identical bytes.

## What was deliberately left out

No photographs are used anywhere; every scene is drawn by the program. No story is illustrated twice. No headline is quoted from a wire; every headline on the page is a paraphrase written for this edition. No story from another day is printed as if it belonged to this one; the three that were tempting are named in the footer instead. No decorative element exists for its own sake: the strips, the map, the legend, and the date check all carry information a reader needs.

## Measurements

The working width is 968 pixels, from margin 28 to margin 996.
The masthead ribbon runs from y 14 to y 58, a height of 44 pixels.
The dateline sits at y 64 in 26-point serif bold, and its subline at y 92 in 12-point sans.
The region strip runs from y 110 to y 136, with chips 17 pixels tall.
The UTC strip runs from y 142 to y 202, with two rows of four stamps.
The numbers strip runs from y 206 to y 236, a dark band 30 pixels tall.
The features run from y 242 to y 390, a height of 148 pixels, in three columns of 314 pixels with 12-pixel gaps.
The grid runs from y 396 to y 616, two rows of 107 pixels with a 6-pixel gap, in five columns of 188 pixels with 8-pixel gaps.
The map section runs from y 622 to y 782, a height of 160 pixels.
The map box itself runs from x 28 to x 468 and y 622 to y 782.
The legend runs from x 480 to x 996 in the same band.
The briefs run from y 788 to y 968, a height of 180 pixels, with a title line and twelve rows of 13 pixels.
The footer runs from y 972 to y 1010, a red frame 38 pixels tall with two lines of 11-point text.
The bottom margin is 14 pixels, from y 1010 to the edge at 1024.

## The colour table

Cream paper: 247, 241, 227.
Paper edge: 232, 222, 200.
Ink: 24, 22, 18.
Muted text: 96, 90, 78.
Red pins and numbers: 178, 34, 34.
Dark red for UTC hours: 139, 0, 0.
Black masthead: 12, 12, 12.
Sea: 214, 231, 238.
Land: 232, 214, 178.
Land edge: 160, 140, 100.
Panel: 255, 252, 244.
Rule lines: 196, 186, 164.
CONFIRMED green: 14, 122, 62.
OFFICIAL blue: 31, 78, 121.
REPORTED ochre: 120, 90, 20.
CLAIM red: 178, 34, 34.
The country palette holds 32 colours, one per country, listed in sources.json, and no two countries share one.

## The fonts

DejaVu Serif Bold carries the masthead, the dateline, and the feature headlines.
DejaVu Serif carries nothing else on the page.
DejaVu Sans Bold carries the region chips, the UTC hours, the numbers values, the grid headlines, the legend numbers, and the briefs numbers.
DejaVu Sans carries the summaries, the strips, the legend, the briefs, and the footer.
The masthead is set at 30 points, the dateline at 26, the feature headlines at 14, the region chips at 12, the UTC text at 11, the numbers values at 15, the grid headlines at 10, the grid summaries at 9, the briefs at 11, the legend at 11, and the footer at 11.
The smallest type on the page is the grid summary at 9 points, and the largest is the masthead at 30.
