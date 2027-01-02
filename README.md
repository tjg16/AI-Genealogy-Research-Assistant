# AI Genealogy Research Assistant

[![Latest release](https://img.shields.io/github/v/release/tjg16/AI-Genealogy-Research-Assistant)](https://github.com/tjg16/AI-Genealogy-Research-Assistant/releases/latest) [![Release checks](https://github.com/tjg16/AI-Genealogy-Research-Assistant/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/tjg16/AI-Genealogy-Research-Assistant/actions/workflows/release.yml)

**Current version 5.5.1** · [Release notes and verified downloads](https://github.com/tjg16/AI-Genealogy-Research-Assistant/releases/latest) · [Try the fictional atlas](https://github.com/tjg16/AI-Genealogy-Research-Assistant/releases/latest/download/FamilyAtlas-Demo.html)

**Start with one family history question. Finish with evidence you can check.**

AI Genealogy Research Assistant is a set of research instructions and optional local tools for an AI assistant. Give it a record, a family story or a working tree. It helps distinguish people with similar names, locate the next useful record and explain which relationships the evidence supports. You can work entirely in chat or keep a private research folder with citations, original documents, a search log and a family atlas.

**[Download the skill ZIP](downloads/ai-genealogy-research-assistant.zip?raw=true) · [Get the standalone guide](GENEALOGY.md) · [Get 26 research templates](downloads/research-templates.zip?raw=true)**

[Quick start](#start-in-two-minutes) · [Search example](#how-a-search-works) · [Sources](#where-it-searches) · [Browser setup](#browser-access-and-preservation) · [Atlas](#explore-your-family-atlas) · [GEDCOM](#export-your-tree-as-gedcom) · [Photo restoration](#restore-family-photographs) · [Updates](#automatic-skill-updates)

## How a search works

> My fictional Vale family appears in Pensacola in 1940 and 1950. Can we place them there in 1945? Start with the two records I supplied. Show me one promising search before opening a website.

1. **Read the evidence.** Compare the two addresses, household members, ages and occupations. Record any differences that could point to another family.
2. **Choose a collection.** The offline directory suggests the 1945 Florida state census for Escambia County. Check whether the relevant district survives and whether the search log already covers it.
3. **Inspect the record when authorized.** Search name variants and compare the household with the original page. A matching surname alone leaves the question open. If an index misses the family, try the address, a neighbor or a nearby page.
4. **Report the result.** Cite the collection and page actually inspected, explain the match or conflict and record what remains unchecked. If access failed, retain the next step. A blocked viewer tells you nothing about where the family lived.

Try the [offline command walkthrough](docs/SEARCH-AND-BROWSING.md) to reproduce the collection choice without sending a query. For a harder identity problem, see [one name, two families](#one-name-two-families).

## Start in two minutes

1. Choose **one** setup below. If you’re unsure, open [GENEALOGY.md](GENEALOGY.md), download the raw file and attach it to a new chat.
2. Copy this prompt and replace the example with your own question. Keep your research outside this public repository.
3. Review the first search plan. Tell the assistant which family clues are recollections and which come from documents. If something is unknown, say so.

> Use AI Genealogy Research Assistant for this session. I want to identify the parents of someone who appears in a marriage register around 1890. I have a photo of the entry. Start with what the record actually says, ask only for missing details and show me the strongest next search. Work in chat until I choose a folder.

### Which setup fits your AI?

On ChatGPT or Claude, look for a skill importer and upload the **skill ZIP** if available. In Gemini, Copilot, Grok or any other assistant that accepts long files, attach **GENEALOGY.md** and ask it to apply the guide. If context is limited, start with the onboarding and core modules. Features depend on your account, tools and permissions. Try the fictional test below before sharing any records.

| Task | Skill ZIP | Markdown guide | What the host needs |
|---|---|---|---|
| Interview, citations, conflict review and DNA match reasoning | Included | Included | Relevant records or authorized match summaries |
| Choose a source by place, date and record type | Offline Python selector | Embedded collection index | Python for the selector or manual comparison |
| Query Chronicling America or Internet Archive | Explicit online command | Guided search | Authorized network access |
| Pace public browser visits | Optional Playwright helper | Manual timing | Compatible Python environment and visible Chrome or Chromium |
| Review an interactive or signed-in site | Supported Playwright actions or manual reservations | Manual timing | Authorized external browser and any required sign-in |
| Save source files and update the research log | Guided | Guided | Writable project storage and download rights |
| Generate a local atlas or GEDCOM file | Scripts included | Supply scripts separately | Python and file access |
| Retrieve supported international boundary layers | Atlas tool included | Supply atlas tool separately | Network for initial download or a populated local cache |
| Use blank project forms | Separate template ZIP | Separate template ZIP | File access or copy the forms manually |

### Choose the format your AI supports

| Available feature | What to use | How to start |
|---|---|---|
| Skill ZIP import | [Skill ZIP](downloads/ai-genealogy-research-assistant.zip?raw=true) | Import this ZIP using your app’s skill manager. Select AI Genealogy Research Assistant. |
| Folder-based Agent Skills | [Skill directory](skills/ai-genealogy-research-assistant/) | Copy the entire `ai-genealogy-research-assistant` directory into the host’s configured skills location. Keep the folder name intact. |
| File attachments or project knowledge | [Standalone Markdown](GENEALOGY.md) | Attach the file, ask the assistant to follow it and confirm the version it can see. |
| Text-only chat or small context | [Core](modules/CORE.md), [interview](modules/ONBOARDING.md) and [SSN handling](modules/PRIVACY.md) | Paste these sections into chat. Add the relevant [specialist modules](modules/) when needed. |
| Only one file is retained | [GENEALOGY.md](GENEALOGY.md) | All 35 sections are embedded. The compact skill entry point requires its packaged guides. |

For ChatGPT, Claude, Gemini, Microsoft Copilot, Grok and other assistants, choose the route your current account and app actually offer. Native skill support, context limits, browser access and file permissions vary. If a ZIP is rejected, download [GENEALOGY.md](GENEALOGY.md) separately. The skill ZIP contains individual guides. GitHub’s **Download ZIP** contains the entire source project and is intended for contributors.

The display name is **AI Genealogy Research Assistant**. The portable identifier is `ai-genealogy-research-assistant`. Hosts that accept explicit skill mentions may use `$ai-genealogy-research-assistant`. Other hosts may show the identifier in place of the display name.

### Check your setup without personal data

> Using only this fictional example, a register says “Person A, guardian of Person B.” Does that establish biological parentage? Tell me which version of the guide you used. Do not browse or save anything.

A good answer records guardianship as stated, keeps biological parentage unresolved, suggests a record that might identify the parents and offers to review the outstanding uncertainty. If the assistant claims to have checked a real record, ask it to identify what it actually inspected. More examples are in [the practice cases](tests/SCENARIOS.md).

A [reusable starting prompt](docs/STARTING-RESEARCH.md) supplies known relatives, source limits and the expected generation-gap report.

### Prompts to try next

> Review these two households. Identify which records are independent, explain any contradictory dates and list the smallest set of records that could distinguish the two parents.

> Use this authorized, anonymized DNA match list to group shared matches. Give alternative relationships for each group and the documentary evidence needed to test them.

> Map this branch by event year. Flag missing historical coverage and list which archives I should check on each side of a border change.

| Start with… | Ask the assistant to… | Take away… |
|---|---|---|
| A person and an approximate year | Trace parents and siblings across households and jurisdictions | A family group with citations for each proposed connection |
| A GEDCOM export | Find duplicate people, weak links and events that don’t fit | A prioritized repair list and reviewable changes |
| A family story about military service | Compare individual assignments with unit movements | A service timeline showing where the paper trail ends |
| An album or folder of scans | Read inscriptions, transcribe handwriting and connect people to records | A searchable inventory with source files and identification confidence |
| A branch you haven’t touched in years | Review previous searches and try witnesses, neighbors and collateral relatives | A fresh research plan that explains which record to check next |

**Free, open source and portable.** Use the Markdown guide with an AI that can read it, or install the packaged skill in a compatible host. No coding, subscription or existing family tree is required to start. Some historical collections require separate access.

## From a research question to a family archive

**Free sources first.** Start with the documents you already have, government archives, public libraries, FamilySearch, local collections, Chronicling America and other relevant no-cost sources. If a free index omits the page you need, the assistant can check an authorized subscription such as Ancestry, Newspapers.com or Fold3. It records why the paid collection matters. It never starts a trial or buys a record. Access depends on your host and accounts.

Try “Verify the parents of my great-grandmother. Start with free records, save the original images and tell me what remains uncertain.” The assistant follows the evidence, records unsuccessful searches and uses collateral relatives to test competing explanations.

| Explore | What to try |
|---|---|
| Research | Review the next searches, competing claims, change history, repeated ancestors, document coverage and family statistics. |
| Kinship | Choose two relatives, follow a connecting path and expand or print an ancestor, descendant or hourglass chart. |
| Map | Play recorded years, filter an ancestral branch, show density and compare historical and modern lines in synchronized views. Automatically import eligible international borders. Add local GeoJSON boundaries and aligned historical map scans for dated overlays. |
| People | Search alternate names, service, occupations and transcriptions. Review a record checklist, rotate scans, compare images and inspect cited stories. |
| Family book | Print a family timeline, household stories, biographies and sources. Use the color selector for system, light or dark display. |

Choose Quick Research, Deep Research, Build My Tree, Document Everything, Verify My Tree, Break Through a Brick Wall, Explore Descendants, Create Family History, Continue Research or Full Autopilot. The assistant can infer a mode from an ordinary request. Autopilot operates within a bounded session. Scheduling, browsing, downloads and file access depend on your AI host.

### Optional private DNA analysis

Use an authorized pseudonymous match list to explore shared cM ranges, Leeds-style groups, shared matches and possible common ancestors. The local helper highlights overlapping groups and documentary leads. It does not read raw genomes or decide parentage. [Consent, schema and example](modules/DNA_GENEALOGY.md).

### Local tools

[Research workflows and input formats](modules/FIELD_GUIDE.md) cover queue ranking, original-source grouping, historical U.S. jurisdiction lookup, verified content backups, per-file rollback, snapshot migration, integrity checks and map import. The bundled research.py runs with Python 3.9+ without network access. Optional Tesseract enables local OCR and Pillow enables visual duplicate suggestions. Handwriting, translation, narrative writing and record retrieval use the host AI’s available tools. Check its work against originals. Match inputs stay separate from the ordinary archive.

## Explore your family atlas

> Build a private atlas from my reviewed records. Show which events have citations, flag uncertain dates and leave unpublished material in my project folder.

The [atlas guide](modules/ATLAS.md) explains how to prepare structured data and generate the local viewer. For a family website, the [edition exporter](modules/EDITIONS.md) creates a password-protected folder and ZIP for review. It requires Python’s `cryptography` package. The full private edition includes living relatives and eligible media by default. For a smaller audience, explicitly request the restricted edition with reviewed deceased people only. It omits attachments and research notes. Review privacy and usage rights and obtain separate owner approval before publication. Verify signed-out access to the site and direct file links before sharing. The exporter never publishes the site.

Replies, reports and atlas displays use American units with original measurements in parentheses when converted. Quotations, transcriptions and original records keep their exact wording and units.

| Start with the family | Read a record in context |
|---|---|
| ![Welcoming homepage with relatives and family branches](docs/images/home.png) | ![Artifact reader with source image, summary, key facts and transcription](docs/images/reader.png) |

| See who was living in any year | Read a life and its facts together |
|---|---|
| ![Lifelines chart showing which relatives were living in 1931](docs/images/lifelines.png) | ![Person page with place trail, life strip, story and facts](docs/images/person.png) |
| **Follow a household through the tree** | **See gaps across generations** |
| ![Family tree with linked relatives](docs/images/tree.png) | ![Ancestor fan chart with names and years on each ring](docs/images/fan.png) |
| **Choose the next research question** | **Explore places and changing borders** |
| ![Research dashboard in the fictional atlas](docs/images/desk.png) | ![Atlas map with event locations](docs/images/map.png) |

**Try it yourself.** [Download the interactive fictional demo](downloads/FamilyAtlas-Demo.html?raw=true) and open it in a modern browser with JavaScript enabled. Save [boundaries.js](downloads/boundaries.js?raw=true) in the same folder for maps. Unlock the fictional demo with `Vale-Demo-Test-2026`. Never use that password for real family data.

Open **Map** to see where each branch lived. Numbered pins show place names, recorded years and how many relatives share a location. Choose a pin to read the dates and citations, then select **Zoom to place**. Try **All events with places** to compare births, marriages and other events with documented homes. The index retains records without coordinates. The map runs offline and sends no family details to a map service.

Open **Lifelines** and drag across the chart. Each line is one life. Names, ages and last recorded places update as the year changes, and a faded end marks a birth or death year nobody has recorded. **Explore** leads to places, family names, the family calendar and lifespan charts.

The welcome page introduces relatives, family branches and archive images. The People directory combines family-line and birth-year filters with search. Save favorite people in your browser and revisit them from the Favorites page.

The fan chart supports **two through eight ancestor generations**, with zoom, person previews and a choice to center on another relative. Every profile includes a connected life story from the available records and a copyable page link. [Website publishing notes and suggested improvements](docs/WEB-PUBLISHING.md).

### One town, two countries

Try two records at the same location in Strasbourg, one in 1910 and one in 1925. Select each event on the map. The assistant can show the border and country label from that period while keeping both original place names intact.

**Automatic international maps** run when the assistant rebuilds your atlas. For personal noncommercial research it uses [ETH Zurich CShapes](https://icr.ethz.ch/data/cshapes/) for dated national and dependent territory borders worldwide from 1886 through 2019. CShapes-Europe fills earlier and later European years where available from 1816 through 2023, with annual precision. Country boundaries do not establish local record custody.

1. The assistant checks the place, date and coordinates of each person and family event. Ambiguous places and dates stay unresolved.
2. The generator fetches only needed public editions, about 25 MiB worldwide and 4.4 MiB for Europe, and verifies their checksums. No names, locations or event dates are sent to the map provider.
3. It saves the files in BoundaryCache under the selected project and embeds relevant outlines in FamilyTree.html. The result works offline. A new run reuses verified files, adds newly relevant features and reports gaps. Manually supplied geographic layers stay intact.

The default is `--maps auto`. Use `--maps cache` to prohibit downloads or `--maps off` to omit CShapes, including for commercial use. Add the option after the project path. CShapes data and adapted map extracts are subject to [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), separate from the MIT software. [Source credits and coverage](skills/ai-genealogy-research-assistant/assets/MAP-NOTICE.md). The public demo uses the offline base layers. Build the bundled fictional example to try automatic downloads.

### Which courthouse held the record?

A family could stay in one house and appear in two counties. Try **Map → Locate** beside **Crestview area, Florida** in the fictional demo. Switch the selected event from 1910 to 1920. Watch the Okaloosa County line appear. Use **Compare year** to explore another December 31, then **Modern** to compare against the 2024 Census layer. The dates and places on the tree stay untouched.

**Follow event** automatically updates U.S. outlines as you select pins or play residences. Zoom to a place for county names and lines. Each shared pin offers a separate event selector. The date above the map tells you which boundaries you are seeing. Only that event controls the outlines, even when other pins remain visible.

The [Newberry Library atlas](https://publications.newberry.org/ahcb/) supplies U.S. county and equivalent boundaries from 1629 and states and territories from 1783 through 2000, where documented. Full dates use the event day. A month or year alone uses its last day. Undated, qualified, ranged and out-of-period dates use a labeled modern reference, including [2024 Census counties](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip). Outside the U.S. use Modern for present-day borders. U.S. historical data ships in the ZIP. International layers are acquired during eligible project builds. County detail is embedded around recorded coordinates to keep the offline file smaller. Regenerate after adding locations. These generalized lines guide research. Check the source atlas and local records before assigning jurisdiction.

Modern country borders, state and province lines in nine countries, regional labels, major cities, lakes and ocean names provide orientation. Use **Fit places**, **World**, zoom controls, dragging or arrow keys. Toggle labels and borders independently. The map groups records at identical coordinates and positions nearby labels to reduce overlap. Zoom or use the place index when a location is crowded. [Map credits and coverage](skills/ai-genealogy-research-assistant/assets/MAP-NOTICE.md).

Start with Clara Vale. Select her father Arthur to see his life alongside the tree. Open Clara’s profile and follow the citation for her 1931 Montréal residence to page 4 of the household register. Then play her two recorded residences and compare the illustrated index cards. One missing sketchbook is deliberately flagged so you can see how the archive handles an incomplete record.

| Explore | What you can do |
|---|---|
| **Tree** | Drag or scroll, zoom, fit and recenter. Open one branch with **+** or reveal another generation across branches. Up to eight generations of ancestors can be open above the focus person. Center on another person to go further. |
| **Person details** | Select a different card to update the details panel, then select it again or choose **Read story**. Review relatives, residences, descriptions, sources and a life story assembled from the recorded events. Relationship labels stay relative to the archive’s starting person, even after recentering; social parentage remains qualified. On smaller screens the panel moves below the chart. |
| **Lifelines** | Drag, use the slider or play the years. See who was living, approximate ages and last recorded places. Share a link to one year. |
| **Places, names and calendar** | Open a page for each recorded place, group people by surname and variant spellings, and see fully dated births, marriages and deaths by month. |
| **Quick find** | Press **/** or Command/Control-K and type a person, place, year, surname or source. Accents are optional. |
| **Fan chart** | Names and years follow each ring, with a shade for every grandparent’s line. Point to or select an ancestor to light the line back to the center. The fan opens at the generations you have recorded, and you can choose two through eight. A dashed outline marks the first missing ancestor on a line. Print it on one landscape page. |
| **People and timeline** | Combine text search with family-line, birth-year and favorites filters. Switch the timeline between short stories with linked source thumbnails and all recorded events, across the family or for one person. The first four-digit year controls ordering. A date qualifier stays visible. |
| **Residence map** | Select **Map residences** on a profile. Play, pause, step or scrub across mapped residences in distinct years. A dashed connection represents an interval between records. Actual routes and historical boundaries are unknown. Undated, approximate, unmapped and same-year entries remain in the index. |
| **Sources and gallery** | Follow citations to specific pages. Open a supported image with **View & compare**, zoom up to 8×, scroll around the scan and compare a second image. Use the arrow keys to browse and Escape to close. Images, PDFs and transcripts open beside summaries, supported facts, archival metadata, credits, related documents and transcription/translation panels. PDF rendering uses the browser’s built-in reader. |
| **Generation gaps** | Review recorded ancestor slots separately from distinct people, missing parents and cyclic links. See the next record to seek for each named person’s missing parents. Plans without a selected collection remain explicitly marked. |
| **Family book** | Print one profile or open **Family book** for a chapter per person and a source register. Choose **Print or save PDF** in a standalone browser. Review living people and sensitive details before sharing. |

**Accessible by design.** Use Tab to move through links, buttons and the chart. Arrow keys pan the focused chart. Labels, numbered map markers and selection outlines supplement color. The archive respects the device’s reduced-motion preference. Playback starts only when requested. Embedded previews may limit printing and access to local files.

**Your archive travels with you.** On request, a capable host refreshes `FamilyTree.html` from reviewed project data. The diagrams, profiles, indexes, map and book run offline. The downloadable fictional demo embeds two purpose-made comparison cards. Real projects retain local links to the research files.

**Try it with fictional data.** Extract the [skill ZIP](downloads/ai-genealogy-research-assistant.zip?raw=true). From the extracted skill folder run the following with Python 3.9+ and open the generated HTML in a browser with JavaScript enabled.

```sh
mkdir demo
python3 scripts/build_atlas.py assets/atlas-example.json demo
```

For your own project, ask “Refresh my family atlas from all reviewed profiles and saved evidence.” The assistant prepares [a snapshot](modules/ATLAS.md) and runs the bundled helper if the host supports file writes and Python. A host without those capabilities should explain what remains. These instructions run during an active session. Nothing watches your computer in the background.

**Keep the file with your records.** The atlas embeds the supplied family information. Pictures and documents use relative links to the original project folders, so copying just the HTML does not include them. Do not put real project snapshots or generated pages in a public repository. The offline map uses [Natural Earth land outlines](skills/ai-genealogy-research-assistant/assets/MAP-NOTICE.md) and supplied coordinates. It makes no geocoding requests.

## One name, two families

*Fictional example. The names, records and findings below demonstrate the method.*

> “My grandmother said her mother was Rose Bell, born around 1890. I found two Rose Bells in the same county. Which one married a railway clerk?”

| Discovery | What changes |
|---|---|
| Two census households contain a Rose Bell of the right age. | The assistant opens two candidate profiles. Matching a name and county is insufficient to merge them. |
| A marriage return names the clerk, gives the bride’s address and lists a witness. | It saves the full page, transcribes the details and searches for the address and witness. |
| A city directory places one candidate’s family at that address. The witness appears as her brother in an earlier household. | The address and family network favor the first candidate. The assistant checks dates and looks for evidence that could rule her out. |
| Two newspaper databases show the same wedding notice. | Both locators are preserved. The repeated notice counts as one underlying source. |
| The return gives the bride’s age but no date of birth. | The marriage identification may be strong while her exact birthday remains open. The assistant proposes a birth or baptismal register as the next test. |

**What you get back:** a [candidate comparison](templates/08_ConflictsAndHypotheses/CandidateMatrix.md), a [timeline](templates/02_Individuals/Timeline.md), the saved records linked to the people they name, and a [written conclusion](templates/09_ProofsAndReports/Proof.md) explaining the evidence. You decide which relationships enter the verified tree.

## Where it searches

The [directory](skills/ai-genealogy-research-assistant/assets/sources.json) contains **234 entries**. It includes all 50 US states, Washington, DC, five US territories and international collections. Some entries are indexes, others are image collections, finding aids or research guides. The assistant selects one relevant lead at a time. A guide and the record it points to form a single evidence trail.

For example, try “Look for Civil War letters from this regiment, including letters from other soldiers in the same company.” The [military guide](modules/MILITARY_RESEARCH.md) explains how to search by state of service and distinguish a unit’s movements from a particular soldier’s whereabouts. For Puerto Rico, the [regional guide](modules/GLOBAL_RESEARCH.md) connects parish registers, civil registration and town-level indexes. If a newspaper title is unknown, [Newspaper Finder](https://newspaperfinder.com/) can help locate a digitized run.

The assistant starts with the **place, period and question**. It identifies who created the record, which office may hold it today, what years survive and whether an image is available. A town that changed counties can send the search to a different courthouse even when the family never moved.

The table includes places the assistant can explore beyond the directory when browsing is available. Only Chronicling America and Internet Archive have built-in catalog query commands. Access to subscriptions must be arranged separately. With no browser, the assistant can still analyze material you provide and prepare targeted searches.

| Research question | Sources the assistant can explore | Evidence it looks for |
|---|---|---|
| Who were the parents? | FamilySearch, Ancestry, MyHeritage, Findmypast, civil registrars, diocesan archives and local churches | Birth entries, baptisms, marriage returns, amendments and informants who knew the family |
| Where did they live and when did they move? | Census schedules, national archives, city directories, local tax rolls, historic maps and the Atlas of Historical County Boundaries | Household members, enumeration districts, occupations, addresses and neighbors who moved together |
| What happened between censuses? | Newspapers.com, Chronicling America, GenealogyBank, Fulton History, ProQuest, NewsBank and local library microfilm | Wedding notices, social columns, court notices, business news, accidents and obituaries naming relatives |
| What if the record never appears in a name search? | FamilySearch Catalog, Full-Text Search, Digital Library, archive finding aids and unindexed local registers | Original pages, handwritten indexes, marginal notes, continuations and entries missed by automated transcription |
| Who inherited the farm or cared for the children? | Probate courts, deed books, guardianship files, tax rolls, Bureau of Land Management land patents and federal land files | Estate distributions, receipts, named heirs, witnesses, adjacent parcels and changes in ownership |
| Where did the family come from? | Passenger lists, port records, naturalization courts, national and provincial archives, The National Archives in the UK and local religious registers | Names in the original language, origin towns, sponsors, relatives at the destination and return journeys |
| Where did a relative serve? | Fold3, the U.S. National Archives, National Personnel Records Center, service history offices, state archives and equivalent institutions abroad | Separation papers, assignment orders, rosters, travel records and dated evidence placing an individual with a unit |
| Where were they buried? | Cemetery and sexton registers, Find a Grave, BillionGraves, VA Nationwide Gravesite Locator and American Battle Monuments Commission | Marker photographs, plot ownership, interment dates and discrepancies between inscriptions and contributed biographies |
| What was everyday life like? | School yearbooks, employer and union archives, Railroad Retirement Board, DPLA, WorldCat, PERSI, HathiTrust, Internet Archive and university special collections | Class photographs, employment histories, letters, maps, manuscripts and contemporary local histories |

### Find a newspaper without repeating searches

> A letter mentions a Civilian Conservation Corps camp in Oklahoma in 1938. Check whether the camp published a newspaper. Look for the camp and company number before searching for a surname.

The [newspaper guide](modules/NEWSPAPER_RESEARCH.md) starts with the publication place and year. For an ordinary Oklahoma report, it suggests the [Gateway to Oklahoma History](https://gateway.okhistory.org/). The camp clue makes a CCC newspaper worth checking. A general Oklahoma search alone will not trigger that specialty guide.

- **Known place and year.** Try the relevant archive, such as Florida’s digital newspaper library, Alabama’s Civil War collection, South Carolina’s historical papers, Canadiana or the Digital Library of the Caribbean.
- **Unknown title or host.** Use Newspaper Finder. For a remaining coverage gap, consult [The Ancestor Hunt](https://theancestorhunt.com/newspaper-research-links.html) for other free holdings.
- **Specific community or institution.** Use a student, religious, labor or language-specific guide only when the evidence or your question points there.

The release adds 33 entries. Four archives require manual access review. Directory links are leads. The assistant checks the publication town, date, edition and page to avoid counting the same issue twice. [Try the offline examples](docs/SEARCH-AND-BROWSING.md#newspaper-examples).

**Follow memorials and their families.** Check each relevant [Find a Grave](https://www.findagrave.com/) individual memorial and its Family Members listing. Follow linked relatives as research leads, compare them with independent records, and preserve permitted headstone photographs and obituary images with memorial IDs, source links and photographer credits. Track missing images and permissions explicitly.

**Research beyond a surname.** The assistant can look for a woman under birth and married names, follow siblings through obituaries, trace witnesses through land transactions, or search a translated place name in its original script. For families affected by enslavement and forced separation, it can compare estate records with labor contracts, Freedmen’s Bureau records and post-emancipation households. A shared surname alone never establishes kinship.

**Already looked everywhere?** The [stalled research protocol](modules/RESEARCH_LOOP.md) records the exact queries, years, collections and pages already examined. It distinguishes a missing volume from a failed name search and suggests a different test. For offline records it can prepare a request identifying the custodian, series and question for you to send.

[Explore the source directory](modules/REPOSITORIES.md) · [Read the search methods](modules/RESEARCH_METHODS.md) · [See the military guide](modules/MILITARY_RESEARCH.md)

## How the tree grows

1. **Anchor the search.** Begin with the last person you can identify confidently. Record the original spelling, known relatives, places and date ranges. Label family recollections and imported claims so they can be checked.
2. **Collect the evidence.** Preserve each permitted file in the chosen working folder. Record who created it, where it was found, the page or image number, the exact wording and which people it concerns. Keep the transcription separate from the interpretation.
3. **Test the identity.** Compare partners, children, employment, addresses, signatures and associates. Check whether two people appear in different places at the same time. Keep competing candidates separate.
4. **Weigh each claim.** Ask who supplied each fact and how they knew it. A death record can establish a death date while leaving a parent’s name uncertain. Follow copied indexes and repeated notices back to their common source.
5. **Challenge the preferred answer.** Search for contradictions and ask what would favor another explanation. For major connections, seek an independent review. If only a self-check was possible, the report says so.
6. **Build one relationship at a time.** Connect records to stable person IDs, distinguish biological, adoptive, step and guardianship relationships, and check timelines, duplicate candidates and reciprocal family links. Keep a reversible record of changes before moving back another generation.

The method follows the five elements of the Genealogical Proof Standard. It calls for a reasonably exhaustive search, complete citations, correlation of evidence, resolution of conflicts and a written conclusion. **You own the final judgment.** The assistant can organize and challenge a case without certifying its own work.

### How certain is the connection?

| Question | Example assessment |
|---|---|
| **Identity** · Is this the right person? | The address and brother’s name support the match. |
| **Fact** · Is this particular detail reliable? | The reported age supports an approximate year only. |
| **Relationship** · Does the evidence establish the family link? | A guardian’s name alone cannot establish biological parentage. |

A proposed relationship starts as a **hypothesis**, moves to the **working tree** when supported, and enters the **verified tree** after the required review and human acceptance. A well-documented ancestor can still have an uncertain connection to you.

[See the evidence rules](modules/VERIFICATION.md) · [Review the tree-building process](modules/TREE_CONSTRUCTION.md) · [Explore the audit checklist](modules/QUALITY_ASSURANCE.md)

### Make sense of DNA matches

With authorized match data, the assistant can compare shared centimorgans, group matches by family branch, build descendant trees and test competing relationships. It considers half relationships, pedigree collapse and endogamy. Shared matches alone do not establish a common DNA segment. Documentary evidence is still required, and the assistant does not upload DNA or contact matches. [Read the genetic genealogy guide](modules/DNA_GENEALOGY.md).

### Pick up where you left off

Each session can leave a [progress dashboard](templates/ResearchDashboard.md), [action list](templates/NeedsAttention.md) and [handoff](templates/SessionHandoff.md). See which ancestral lines have evidence, which records are still missing and exactly where to resume. If you switch AI tools, you can take those files with you.

## What happens during a project

The interview adapts to your goal. A single transcription can start immediately. For a larger case, the assistant asks about the destination, the first person or document, approximate dates and places, existing research, available collections, language and boundaries. It accepts partial answers. A typed folder path alone does not grant access.

| You can ask | What you should receive |
|---|---|
| “Start with this census page.” | A transcription, uncertain readings, household relationships as recorded and an exact locator when available. |
| “Are these two people the same?” | A side-by-side comparison of dates, relatives, addresses and conflicting evidence before any merge. |
| “Verify the tree.” | A read-only audit of duplicates, dates, unsupported relationships, citations and missing files. |
| “Find supporting documents.” | Prioritized searches, original images where permitted, provenance and an account of unsuccessful searches. |
| “Research this service history.” | Separate timelines for the individual and unit, with gaps clearly marked. |
| “What needs attention?” | A short list of tasks that genuinely need your input. |
| “Create a handoff.” | The current question, verified conclusions, open conflicts, files, access gaps and exact next step. |

See [all example requests](modules/COMMANDS.md). These are conversational prompts. No special command syntax is necessary.

### Date corrections and your review

In an editable working copy, two or more independently verified sources can justify correcting an entered date if they establish the same person, event and replacement at the stated precision and resolve material conflicts. A read-only audit only proposes the change. Originals remain intact. The report records old and new dates, citations and the reason. Identity merges and parent changes still require separate review.

Ask to review **What is still uncertain** for numbered options. You can answer “1A, 3B” and leave item 2 open. A saved handoff preserves the item mapping for the next session.

### Browser access and preservation

**Playwright is optional.** It lets Python operate a compatible browser. The skill does not check for or install it at startup. You can plan searches, review documents and use the two catalog commands without it.

The assistant checks existing evidence before opening a site. Supported browser visits and catalog commands share a local limit of one active action per provider, minimum delays and hourly caps. The helper can switch to another approved task during a short wait. It saves checkpoints and suppresses duplicate completed requests for 24 hours. Your private research log keeps the citations and actual findings.

The public reader handles static pages. It blocks automatic redirects and JavaScript. A compatible host can also wrap individual actions in an authorized Playwright tab. Ordinary browser tabs and standalone Markdown sessions require manual pacing. The skill cannot guarantee that a website will never restrict access.

For sign-in, use the authorized external browser. Enter passwords and verification codes directly on the site. If the site asks for human verification, stop and resume only after the access issue is resolved. A blocked page stays an open research question.

[Setup, examples and recovery](docs/SEARCH-AND-BROWSING.md) · [Provider limits and browser rules](modules/AUTOMATION.md) · [Preserving original records](modules/DIGITAL_ARCHIVE.md)

The kit covers historical jurisdictions, collateral relatives, military service, authorized DNA analysis, handwriting, OCR, photos, source dependencies and stalled research. It provides procedures for GEDCOM 5.5.1, GEDCOM 7, GEDZIP, CSV, JSON, SQLite, Markdown, plain text and PDF. Actual conversions, browsing, backups and file writes require tools on the host. The included GEDCOM writer requires Python 3.9 or newer. The limiter uses Python’s built-in SQLite support. Research runs during the active session.

## Automatic skill updates

The skill checks for the latest published stable release when an agent starts or resumes using it, where the host permits Python or web access. Every enabled online load checks GitHub again, even if the previous check just succeeded or failed. For example, a release published five minutes after your last check is eligible on the next load. The 24-hour cache is used for offline lookups and to avoid repeating the same notice or failed installation. If GitHub is unavailable, research can continue. These checks depend on the host following the startup instructions.

**Notify-only is the default.** To run a normal check from the installed skill directory, use the following command. A fresh online response includes `"cached": false`.

```sh
python3 check_update.py
```

To enable automatic installation of newer stable releases within the installed major version:

```sh
python3 check_update.py --set-mode auto
```

The preference applies to later startup checks. Use `--set-mode notify` to keep notifications without installation, or `--set-mode off` to disable checks. `--install` authorizes one installation of a newer stable release; major upgrades otherwise produce a notice. Use `--offline` to consult only a fresh cache, or `--no-cache` for a notify-only check without state writes. You can also tell an agent “enable automatic skill updates” or “notify me without installing.”

The updater verifies the downloaded ZIP checksum, package manifest, version and Python syntax, creates a verified backup, and stages replacement with rollback on failure. It preserves added local files and refuses modified managed files, source checkouts, symbolic links or research folders inside the installation. **Research archives stay outside the installation and are never updated by this helper.** A blocked installation leaves a release link for manual handling. Failed automatic installations are not repeatedly attempted within 24 hours.

Settings, cache and backups live outside the skill under an installation-specific directory in `XDG_STATE_HOME`, `LOCALAPPDATA`, or `~/.local/state/ai-genealogy-research-assistant/`. The helper sends only generic requests to the official GitHub repository and release download hosts. A different install path has separate preferences. Use `--state-dir` for an explicitly selected state location outside the installation and archive.

Installations older than 4.8.4 need a manual update to receive the updater. For the move from 4.x to 5.x, follow the [major upgrade instructions](docs/SKILL-UPDATES.md#upgrade-from-4140-to-5x). Hosts using uploaded ZIPs or a pasted Markdown guide may require manual replacement or re-upload. Reload the skill or start a new session after installation; a running agent may still have old instructions in context. A launcher that invokes the helper by its absolute path from outside the installation before loading the skill provides stronger enforcement. These are startup checks, not background monitoring. [Operating and recovery instructions](docs/SKILL-UPDATES.md).


## Export your tree as GEDCOM

> Export my verified family tree as a GEDCOM file. Include living people and citations. Tell me how many people and families were saved, which records could not be represented and what validation passed.

The [skill ZIP](downloads/ai-genealogy-research-assistant.zip?raw=true) includes an offline Python writer targeting **[FamilySearch GEDCOM 7.0.18](https://gedcom.io/specifications/FamilySearchGEDCOMv7.html)**. An assistant with file and Python access can prepare the input and write a new UTF-8 `.ged` file when you ask. The file can carry names, family links, common events, qualified dates, Unicode text, notes, citations and references to media. Keep the media folder alongside the file.

**Try the fictional family first.** From the extracted skill folder, run the following with Python 3.9 or newer. There are no package dependencies.

```sh
python3 scripts/export_gedcom.py assets/example.json example.ged
```

Expect three people, one family, one source and no media. Try importing the result into an empty test tree. The writer refuses to overwrite existing files. For real research, use a reviewed copy of your data and choose a new file in your research folder outside this repository.

- [Example input](skills/ai-genealogy-research-assistant/assets/example.json) · [Writer source](skills/ai-genealogy-research-assistant/scripts/export_gedcom.py) · [Supported fields and limitations](modules/EXPORTS.md)
- The writer takes a structured JSON export snapshot. It checks counts, references, reciprocal family links and the saved bytes. It rejects unsupported fields instead of silently discarding them. It is not a general GEDCOM converter or an importer.
- For full-fidelity vendor extensions, historical calendars, GEDZIP or legacy 5.5.1 use a compatible external tool. The Markdown-only installation needs a separate writer. Keep originals and review the exported file locally before sharing. Avoid uploading real family records to online validators.

The release checks compare the bundled fictional export with the [official FamilySearch release tables](https://github.com/FamilySearch/GEDCOM/releases). They check permitted structures and how often each may occur. Test a copy in your destination application before replacing a tree. Individual applications can interpret notes, media and relationships differently.

## Restore family photographs

Ask “Restore the family portrait in A012 and preserve the original.” The genealogy assistant automatically uses [AI Photo Restoration Assistant](https://github.com/tjg16/AIPhotoRestorationAssistant) for requested repairs. Simply finding, matching or cataloging photos leaves them untouched.

**One-time setup**. Install the [companion 1.x runtime and local models](https://github.com/tjg16/AIPhotoRestorationAssistant#start-here) on the same computer. Its Python environment is independent of the genealogy skill. Run `photo-restore doctor` and `photo-restore models --verify`. The bridge searches PATH, the user's .local/bin and the companion's original macOS installation. Set `GENEALOGY_PHOTO_RESTORE` to an absolute executable path for another environment. Other genealogy functions work without this optional dependency.

The agent checks rights, project privacy, image contents and sensitive identifiers before local processing. For a manual test from the installed genealogy skill, use the following only after completing that review.

```sh
python3 research.py restore-photo "/path/Family" "04_Photographs/A012.tif" --reviewed
```

The default faithful treatment saves **one quality-100, 4:4:4 JPG** at `04_Photographs/Restored/A012.tif-restored.jpg`. Subfolders are preserved. The helper verifies the master and derivative hashes and returns lineage as JSON on screen. It creates no report, changes no tree and publishes nothing. Existing results are protected. Review details against the master before display. Generated details and inferred colors are never independent evidence.

Use `python3 research.py restore-photo --help` for options including targeted scratches, glare, stains and requested colorization. The older `research.py restore` command is for revision rollback. For photos outside a project the agent can use the companion directly. A chat-only host without access to local commands can explain the [workflow](modules/DIGITAL_ARCHIVE.md) but cannot run it. Missing tools or models leave the repair pending without a cloud upload.

## Where the assistant saves evidence

**Choose your research folder once.** The default access check covers the project root and all 13 ordinary research directories. Restricted SSN storage is excluded. The assistant checks access when each run starts and requests missing permissions together where possible. It saves permitted documents, scans, photos and other linked files without asking about each one. It verifies the final copy and records any gaps. Research never requires publishing the family archive.

For a local project the bundled `python3 check_access.py "ABSOLUTE_PROJECT_ROOT"` checks storage by creating the ordinary research folders and testing temporary file write, readback and cleanup. For custom layouts, append the desired relative folder names. Run this only for a project you authorize for writes. Browser permissions, authentication and copying rights are checked separately. Some prompts appear only at first use. The assistant cannot grant itself access, bypass site limits or approve purchases. Chat-only and read-only sessions stay that way.


By default the assistant saves every permitted file it finds that can be linked to a person in your project. This includes records that disagree with the current tree. Choose a working folder once. The assistant uses the following destinations or their existing equivalents.

| Evidence | Folder within your research project |
|---|---|
| Certificates, census images, articles, PDFs and other documents | `03_OriginalRecords/` |
| Photographs, album images and headstone photos | `04_Photographs/` |
| OCR, transcriptions and translations | `05_Transcriptions/` |
| Audio, video and other media | `14_OtherMedia/` |
| Source links, storage paths and outstanding downloads | [Asset inventory](templates/07_EvidenceAndCitations/Assets.md) in `07_EvidenceAndCitations/` |

A census image naming three people is saved once and linked to all three profiles. The assistant reopens the saved file and checks its contents. The [run report](templates/09_ProofsAndReports/RunReport.md) separates new files, verified copies already on disk, incomplete downloads, pending items and citation-only records. If a platform cannot write to your folder, the assistant offers an archive when possible or records exactly what still needs saving. Copying restrictions and SSN safeguards still apply.

## Keep your research separate

**Only the generic instructions, software and blank forms belong in this repository.** Never upload a family tree, filled form, DNA results, private correspondence, credentials or images of family documents to a public issue or pull request. A file ignored by Git is not an access control.

1. Choose a separate folder you control. Copy the [blank forms](templates/) you need there. Existing research folders can be mapped in place.
2. Start with [ProjectProfile.md](templates/ProjectProfile.md) and [ResearchPlan.md](templates/ResearchPlan.md). Use [NeedsAttention.md](templates/NeedsAttention.md) for human decisions and [ResearchDashboard.md](templates/ResearchDashboard.md) for progress.
3. Capture the results in the [run report](templates/09_ProofsAndReports/RunReport.md). Keep [SessionHandoff.md](templates/SessionHandoff.md) and [ProjectState.json](templates/10_StructuredData/ProjectState.json) for the next session. For chat-only work, save the equivalent text yourself.
4. To switch platforms, provide the same version of the guide, a reviewed handoff and only the source material needed for the next question. Reconfirm file and account access.

The research rules include living people and people of unknown life status. Social Security numbers are automatically excluded, including partial values and numbers belonging to deceased people. Review embedded images, metadata and OCR before sharing anything. The instructions cannot guarantee automatic redaction. Respect authorization, consent, copying restrictions and the limits of your chosen provider. The assistant must not publish research, edit online trees, contact relatives or purchase records.

## Update or customize

**Using a newer version:** check [VERSION](VERSION) and [CHANGELOG.md](CHANGELOG.md). Back up any custom instructions. Replace the old skill or attachment, start a fresh session and repeat the fictional test. If migrating from `genealogy-research`, disable the old entry after confirming the new one works. The identifier changed. Leave existing family data and completed forms in place. The project-state schema can stay at 4.2 until a data migration is required.

**Changing the instructions with any AI:** give it [UPDATE.md](UPDATE.md), the relevant files from [modules](modules/), and the change you want. An AI with file access can rebuild the distributions. A chat-only assistant can return a focused patch or complete replacement module. A maintainer must review and rebuild before distribution. The kit never updates itself silently.

> Read UPDATE.md. Change only the relevant source module for the following request. Preserve unrelated research rules and add a fictional test. If you can run tools, rebuild and report the checks. Otherwise return a patch with file paths and list the checks still needed.

### For maintainers

The builder uses the Python 3.9+ standard library. Tests require `cryptography`. For the optional Chrome integration test and other prerequisites, see [maintainer setup](UPDATE.md#when-file-editing-and-python-are-available). Run these commands from the project root in the prepared environment.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tests
```

Maintain collection entries in [tools/sources.txt](tools/sources.txt). The builder validates source IDs, alternative IDs, date intervals and normalized URLs. It reads the directory, ordered modules, version, license and approved blank templates. It creates the standalone file, skill folder, two ZIPs and [SHA-256 checksums](downloads/SHA256SUMS) locally. It performs no network operations. Review the resulting diff before contributing. See [UPDATE.md](UPDATE.md) for release instructions and [CONTRIBUTING.md](CONTRIBUTING.md) for examples and reporting guidelines.

### Release history and roadmap

The [changelog](CHANGELOG.md) records changes by version, including automatic international boundary matching in 4.8.1, release verification in 4.8.2, and the expanded archive reader, story timeline and generation-gap plans in 4.8.3. GitHub shows the last commit that changed each file. Check VERSION and the tagged download for the package version. The project schema and GEDCOM standard have separate version numbers.

Future priorities include broader historical coverage with documented licenses, GEDCOM round-trip tests in additional applications and more keyboard navigation tests for the atlas. These are proposals. Share a fictional example when suggesting improvements.

## Acknowledgments

Research ideas were informed by [Genealogy Agent Skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills). This project has an independent implementation.

## License

[MIT](LICENSE) covers this kit, including its blank forms. Retain the copyright and permission notice when redistributing it. The license grants no rights to records, subscriptions or material obtained from other sources.
