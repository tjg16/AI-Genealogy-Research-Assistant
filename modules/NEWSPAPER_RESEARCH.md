# Newspapers, legal notices and community reporting

## Choose one route for the question

Start with saved pages, citations and coverage logs. Identify the publication place and event date. If the exact issue is already available, inspect it directly. Run `python3 scripts/discovery.py route US-FL newspaper --year 1945` from the skill folder to plan a search offline. Supply the publication jurisdiction even when the subject lived elsewhere.

| What remains unknown | Record type | Next step |
|---|---|---|
| A local report or death notice | `newspaper` or `obituary` | Start with an applicable local archive. Check the title, edition and surviving dates. |
| Title or digital host | `newspaper-title` | Use [Newspaper Finder](https://newspaperfinder.com/) for location and date. |
| A gap in digitized coverage | `newspaper-gap` | Check [The Ancestor Hunt](https://theancestorhunt.com/newspaper-research-links.html) for another free holding. For Puerto Rico and other covered Caribbean locations, use its [Caribbean directory](https://theancestorhunt.com/blog/historical-free-caribbean-newspapers-online/). |

These are separate questions. Skip every step that cannot resolve the remaining gap. Select one lead, inspect it, then reassess. Use `--skip ID` for a covered or unsuitable lead. The directory and its many links do not constitute a search queue. Use authorized subscriptions only when needed to fill a specific gap.

## Regional collections

Use the Florida Digital Newspaper Library for Florida, Historical Newspapers of South Carolina for South Carolina, the Gateway to Oklahoma History for Oklahoma, and Alabama Civil War and Reconstruction Newspapers for 1861–1877. Check Canadiana for Canadian publications and the Digital Library of the Caribbean for applicable island and regional titles. Date windows are search hints. Confirm the actual town, title, language and issue before recording coverage. For instance, the [Gateway’s March 1940 issue](https://gateway.okhistory.org/ark%3A/67531/metadc1992893/) illustrates why a homepage summary alone cannot establish the last surviving date.

New York State Historic Newspapers, Fulton History, Pennsylvania Newspaper Archive and Catholic News Archive have method `manual`. Access could not be confirmed at review. The public browser helper and online check command return `manual` without opening these providers. Use the [external browser procedure](AUTOMATION.md) with manual reservations only when relevant and permitted. Stop for access restrictions. A JavaScript-dependent viewer may also require interactive review.

## Specialized papers

Choose a specialized type only when the user requests that press or documented evidence connects the question to its readership, institution or activity. A surname, language guess or location alone cannot establish ethnicity, religion, employment or tribal affiliation. Use the newspaper’s place of publication. A German American paper published in Wisconsin uses `US-WI`.

| Documented clue | Record type |
|---|---|
| Farm, union or labor organization | `newspaper-farming`, `newspaper-labor` |
| Civilian Conservation Corps camp, 1933–1942 | `newspaper-ccc` |
| School or college attendance in the US or Canada | `newspaper-student` |
| Catholic, Protestant or Jewish press | `newspaper-catholic`, `newspaper-protestant`, `newspaper-jewish` |
| African American or Indigenous press | `newspaper-black`, `newspaper-indigenous` |
| Family separation and reunion advertisements | `newspaper-reunion` |
| Japanese American incarceration camp, 1942–1946 | `newspaper-incarceration` |
| Alternative press | `newspaper-alternative` |
| US community or immigrant press | `newspaper-french`, `newspaper-german`, `newspaper-hispanic` (includes Portuguese American), `newspaper-irish`, `newspaper-italian`, `newspaper-japanese`, `newspaper-nordic`, `newspaper-polish`, `newspaper-swedish` |

For a known camp in 1938, use `route US-OK newspaper-ccc --year 1938`. Verify camp name and company number before attributing an article to a person. For a missing Catholic issue in the US, use `route US-PA newspaper-catholic --skip cathnews` to look for other holdings. Never open every specialty list. All Ancestor Hunt lists share one provider limit.

## Verify the issue

Before downloading, compare the publication town, masthead, issue date, edition and page against saved copies. Reuse an existing scan and record additional locators. Keep distinct editions or better images where useful. Cite the holding institution and exact page. A directory, an OCR transcript and the same issue on another platform represent one underlying record. Distinguish a reprinted story from independent reporting.


Find titles for the event town, county seat, regional hub and relatives’ towns. Verify masthead changes, missing issues, language, editions and microfilm holdings in the newspaper directory (dir) or national catalog. Try free scans first, then authorized subscriptions for gaps. American Stories is derived OCR. Check the original issue before citing words.

Search the event week, then surrounding months and anniversaries. For each competing household search spouse initials, “Mrs.” plus spouse name, maiden names, siblings, addresses and employers. Try split columns, hyphenated surnames, distinctive short phrases and manual browsing of the relevant section when OCR fails.

- Kinship clues include engagements, marriage licenses, divorces, reunions, church visitors, society columns, birthdays, school honors, hospital lists, funerals and pallbearers.
- Residence clues include business openings, service news, transfers, accidents, sheriff sales, estate creditors, missing heirs, chancery summonses and court calendars. Treat allegations as allegations.
- Check neighboring columns, continuation pages and subsequent corrections. Cite title, city, date, edition, page, column, headline and image locator. Group reprints by origin. Resolve namesakes against household timelines before linking a clipping.
