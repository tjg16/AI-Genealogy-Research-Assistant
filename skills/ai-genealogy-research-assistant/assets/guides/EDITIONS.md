# Family storytelling and website editions

Use the [atlas](ATLAS.md) as a private research view. Work from a reviewed Atlas.json in 10_StructuredData. Keep original records and the authoritative tree intact. The following views work locally. Run JSON examples as [case requests](CASEWORK.md) beside the snapshot, substituting project IDs. Use only the guide and records relevant to this request. Do not upload family data to enrichment services or publish by default.

## Follow a life

* **Lifelines.** Open Explore, then Lifelines, or select Lifelines on a profile. Every person with a usable year gets a line on a shared scale, grouped by generation around the chosen person. Drag, use the slider or play the years. Living in a year means the year falls between recorded birth and death years. A faded end means that year is not recorded. Never read it as a birth, a death or proof that someone was still alive. People without a usable date are listed separately. A year has its own link, such as `FamilyTree.html#lifelines/P1/1912`.
* **Migration.** Open a person and select Migration. Play, step, zoom or use the year controls. The sequence uses mapped birth, residence, census, immigration, emigration and death events. It excludes uncertain dates, overlapping date intervals and missing coordinates from playback. Keep those records in the chronology. Lines show straight-line connections, not proof of a route or travel date. Never join different people's tracks into one trip.
* **Personal booklet.** Open a profile and select Personal booklet. Turn between Life, Places, Family and Documents. Print or save PDF includes all four leaves. Review page breaks, photos, citations, relationship labels and living people before sharing. The Places leaf includes other people recorded there. A personal booklet is not a privacy filter.
* **Family figures.** Show the ten largest entries first and leave out empty sections and journeys under half a mile. Show the number of comparable lives alongside year spans. Occupations count distinct people per recorded label. Spousal distances use the two mapped birthplaces of couples with a recorded marriage. Journey miles sum great-circle distances between successive eligible records. Flag small samples, partial coverage, historical place ambiguity and rounding. Avoid claims about actual distances traveled or precise ages.
* **Contemporaries.** Choose a person in Family figures or see the Family leaf. Display intersecting birth and death year intervals, including single shared calendar years. Missing or conflicting years remain unknown. Shared years do not establish acquaintance or presence on the same day.

## Explore the whole family

* **Explore** gathers every view. **Quick find** (the / key or Command/Control-K) searches people, places, years, names and sources.
* **Places** groups events by the exact recorded place text. Different spellings stay separate until a reviewer reconciles them. Do not merge them to tidy the page.
* **Family names** groups people by recorded surname and lists other recorded spellings. A shared surname does not establish kinship.
* **Through the year** lists births, marriages and deaths with a full day, month and year. Approximate, partial and ranged dates are left out and counted.
* **Facts** on a profile marks recorded events with no linked source. A link shows where to look. It is not a proof rating, so do not describe it as one.

## Add historical context

1. Research the exact historic locality, calendar and event date. Prefer station registers, historical weather services and local archives. Record the station or grid, distance, units, time basis, period, source ID and page or persistent locator. Keep this evidence separate from the vital event. Never invent weather. Write summaries in American units such as °F, inches and miles. When the source used another unit, convert it and give the original figure in parentheses. For live access follow [browser rules](AUTOMATION.md). Work from saved sources when offline.
2. On a reviewed event or residence with date and place, add an optional weather object. Observation means a measured station record. Reconstruction means a modeled estimate. Both require an identical exact event date in day, uppercase English month abbreviation and four-digit year form. Season means broad regional context and must never assert conditions on the day. Use the appropriate hemisphere. Leave weather absent when evidence is unavailable.
3. For place history add entries to research.places with title exactly matching the event place, text, optional period, media IDs and citations. Include a period-appropriate map, photograph or local historical account when permitted. Distinguish a jurisdiction change from a household move. A general account does not prove a person's involvement. The place index and booklet show matching context. Use the original source's exact wording for disputed place identifications.
4. Review the facts, use the authorized working-copy workflow and refresh the atlas. Check that each citation resolves and keep rights and credits with the assets. For example, this fictional observation belongs inside a matching dated event. It requires source S4 in the snapshot.

```json
{"kind":"Observation","date":"8 JAN 1912","station":"Fictional harbor station, 3 miles east","summary":"Snow reported at the station. Conditions at the house are unknown.","citations":[{"source":"S4","page":"Daily log, sheet 8"}]}
```

## Photo workshop and correction overlay

Open Research, then Photo workshop, or run `{"action":"workshop","limit":5}`. Compare names, year cues and metadata against the original caption, provenance and independent records. The tool suggests candidates based on labels and filenames only. It does not identify faces or silently attach records. Keep unresolved matches unassigned.

To retain a reviewed correction across imports, use a request like this fictional example.

```json
{"action":"remember","group":"media","id":"D7","field":"people","value":["P1"],"reason":"Box 3, annotated reverse and matching register"}
```

Review the before and after fields. Supply the entire replacement field, retaining existing entries. Repeat with approved set to the proposed digest to save a rule in Corrections.json. This changes neither the source nor the current atlas. Supported fields are people names, residences, events and stories, plus media people, title, date and credit. Keep one rule per field. Back up and review the sidecar before changing any prior rule.

For the current or a newly imported snapshot, reconcile the ID crosswalk first. Run audit, then `{"action":"replay","base":"audit digest","reason":"Reviewed overlays","revision":"r12"}`. Review affected records, skipped rules, changed identities and competing evidence. Repeat with approved equal to the new proposal digest to apply through the checkpointed transaction. Rules check ID, original field and identity cues. They cannot prove identity. Recheck original files if content could have changed. A mismatched record requires separate review. Regenerate the atlas and any publications only after approval.

## Website export and privacy

1. Confirm audience, permitted names, usage rights, locations, credits, captions and links. Work only on a separate copy. A private website still requires authenticated hosting. A hidden URL, robots file or private source repository is insufficient access control.
2. For an owner-local edition use `{"action":"website","edition":"private","output":"FamilyPreview","media":["D7"]}`. All eligible snapshot text and relationships, including living people, remain visible. Only explicitly selected supported files are copied. Use approved JPEG, PNG, WebP, GIF, PDF, MP3 or MP4 files from the project. Review every file, especially metadata and background details. Unselected files have no copied payload. Do not put this edition on public hosting.
3. For a restricted public edition use `{"action":"website","edition":"public","output":"PublicPreview","title":"The Vale family","people":["P1","P2"],"excludeNames":["Example Protected Name"]}`. Include only explicitly approved people with a cited dated death. Resolve conflicting dates, uncertain death grades and living flags first. Verify death, consent where relevant and source quality manually. The builder remaps IDs, filters relationships and allows only primary names, selected vital and residence dates, places and rounded map coordinates. It omits files, research notes, weather, occupations, detailed stories, source text and other free-form material. Review retained places for private addresses. Full documentation stays in the private archive. The optional title is 1 to 80 plain characters and appears as the site heading and browser title. Suggest a family or place name and confirm it, because it is public. The page drops research prompts, source notices and empty sections for visitors. A detected privacy issue blocks this edition. Name screening cannot find every alias or private detail.
4. Both commands create a fresh named directory beside the request with site/index.html and site.zip. The map build is offline. Open the site locally, verify navigation, assets, attribution and print output. Try Lifelines, a place page, Quick find and a phone width. In a public edition confirm that the title, places and calendar dates are ones the family agreed to show. Inspect the generated data and scan report, including manual-review findings. A new export must use a fresh name. The ZIP opens at index.html after extraction.
5. Only after explicit publication authorization, upload the contents of site to the intended static host. Keep private inputs, source history and backup files off the host. Confirm access controls and test the actual public response before announcing a URL. No case command performs deployment.
