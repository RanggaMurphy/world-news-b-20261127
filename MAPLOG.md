# Map log: how the world map was drawn

## Why the map matters

The competition asks for one day's news in one image, and a summary of the world's news needs the world in it.
A map that is only a decoration would fail the brief, and a map that is wrong would fail the reader.
This file records how the map on the page was built, polygon by polygon, so any reader can check it against an atlas.

## The dataset

The map is drawn from a hand-written landmass dataset in render.py.
It holds twenty-two polygons with 410 points in total, each point a longitude and latitude pair.
The polygons were written from the author's knowledge of the world's coastlines, not copied from a dataset, because the build container has no geographic data and the renderer must carry its own.
The coarseness is deliberate: at the size the map is drawn, fine detail would turn to noise, and a recognisable outline matters more than a precise one.

## The polygons, in order

North America holds 54 points, from the Arctic coast of Alaska around the continent to the Yucatan and back up the Atlantic seaboard.
Its shape carries the Alaskan panhandle, the Pacific coast, the Baja peninsula, the Central American isthmus, the Gulf of Mexico, Florida, and the Atlantic coast to Newfoundland.
Greenland holds 12 points, a large island north-east of Canada with its characteristic northward tilt.
South America holds 31 points, from the Caribbean coast down the Pacific side to Tierra del Fuego and back up the Atlantic side to the Guianas.
Africa holds 41 points, from the Strait of Gibraltar around the Mediterranean, down the Red Sea coast, around the Cape, and back up the Atlantic coast to Morocco.
Eurasia holds 118 points, the largest polygon, from Iberia around the Arctic coast to Chukotka, down the Pacific coast through Japan's neighbours to Vietnam, around the Malay peninsula, up through India and Pakistan, around Arabia, and back along the Mediterranean to Iberia.
Britain holds 8 points, Ireland 7, Iceland 7, each a small island polygon off the Eurasian coast.
Japan holds 17 points, a chain running north-east from Kyushu to Hokkaido.
Sumatra holds 8 points, Java 8, Borneo 9, Sulawesi 6, New Guinea 9, the Philippines 12, Sri Lanka 4, Taiwan 4 — the islands of South-East Asia and the western Pacific.
Madagascar holds 8 points off Africa's south-east coast.
Australia holds 26 points, from the north-west cape around the southern bight to Queensland and back along the Top End.
New Zealand holds 12 points, two islands drawn as one polygon for simplicity.
Cuba holds 8 points in the Caribbean.
Antarctica holds 9 points, a sliver along the bottom of the map.

## The projection

The projection is equirectangular: longitude maps linearly to the horizontal axis, latitude linearly to the vertical.
The map box runs from longitude -180 to 180 and latitude 80 to -55, drawn into 440 by 160 pixels.
The horizontal scale is 1.22 pixels per degree and the vertical scale is 1.19, close enough that the continents keep their true shapes.
The latitude range cuts off the far north and the far south, which is why Greenland's top and Antarctica's bulk are not shown, and why the map's bottom edge is a sliver of Antarctica rather than the continent itself.

## The pins

Thirteen pins sit on the map, one for each illustrated story, at the true longitude and latitude carried in sources.json.
The pin dots are red, five pixels in radius, with a white outline so they read against any land colour.
Where pins cluster, the number label is offset with a thin leader line back to the true dot: Brussels, Stockholm, Madrid, and Zaporizhzhia in Europe, and Gaza, Cairo, Kuwait, and Jazan in the Middle East.
The offsets are recorded in render.py as PIN_OFFSETS, and the dots themselves never move from their true positions.

## What was checked

The map was checked against an atlas in the author's head, not against a dataset, and the check was visual: does North America look like North America, does Africa look like Africa, is India a triangle, is Arabia a peninsula, is Australia in the right place relative to Asia.
The first render showed the continents recognisable and the pins in the right countries, and the second render confirmed it.
The known simplifications are recorded here rather than hidden: New Zealand is one polygon, not two; the Indonesian islands are simplified; the far north is cut off; Antarctica is a sliver.

## The legend

The legend sits to the right of the map, near the middle of the section, with the note about the numbering above the list.
Each entry reads number, country, then city, with the country in its own colour and the city in black.
The colours are the same palette as the briefs, so a country is the same colour wherever it appears on the page.
Spain's colour was changed during the build from a red close to the pin colour to a magenta pink, after the first render showed the legend entry reading as two reds side by side.
