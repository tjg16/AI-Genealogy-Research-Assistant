# Publishing the family atlas

The atlas is a static website with no required server, database, remote fonts or analytics. The same HTML works locally and on a modern static host. The updated template is in `skills/ai-genealogy-research-assistant/assets/atlas.html`; the rebuilt fictional preview is `downloads/FamilyAtlas-Demo.html`.

## What visitors can do

- Start on a homepage with the starting person, a lifelines chart, relatives to explore, dates this month, family branches and image previews.
- Drag through Lifelines, or play the years, to see who was living, their approximate age and where they were last recorded. Each year has its own link.
- Browse a page for every recorded place, an index of family names, a calendar of birthdays and anniversaries, and charts of lifespans and births.
- Press / or Command/Control-K for Quick find across people, places, years, names and sources.
- Follow a person through a clickable life strip, a place trail, a facts sheet, grouped relatives and a timeline with ages. Section links stay in view on long profiles.
- Read in a light or dark theme that follows the device or a chosen setting.
- Combine full-text search, a family-line selection and birth-year bounds in the people directory. A family line includes the selected relative plus recorded ancestors and descendants. Date ranges match by overlap; unknown birth years can be included explicitly.
- Save favorite people from profiles, homepage cards or the directory. Revisit them on the Favorites page or filter the directory to favorites only. Favorites stay in local browser storage on the current device, separated by archive title and starting-person ID. If storage is blocked, favorites work for the current visit.

- Read a life story on every profile, bringing together recorded events, relatives and personal notes. Sparse profiles say when the available account is limited. Supplied story chapters appear alongside the generated account, and citations stay available.
- Explore two through eight ancestor generations in the fan, plus the center person. Point to or select an ancestor to follow the line back to the center. Print the fan on one landscape page. Zoom to 500%, scroll, preview a person, open their story or center the fan on that relative to continue exploring.
- Expand individual pedigree branches through eight ancestor generations, pan, zoom and fit the tree. Existing kinship tools offer ancestor, descendant and hourglass views.
- Preview photos and image scans directly on person and source pages. Select a preview for a full-window viewer with zoom up to 800%, rotation and side-by-side comparison.
- Preview PDFs inline and open a full-window document reader with 50% to 400% zoom controls, fit-to-width, a page selector and an original-file link. PDF display uses the browser’s built-in PDF reader, so support and fragment-based zoom vary by browser. The original-file link remains available.
- Read transcripts in a preview and adjustable-size reader, including when a source file is unavailable. Other document formats such as DOCX, TIFF and HEIC need a linked browser-compatible image, PDF or supplied transcript for an on-page preview.
- Read artifact summaries, supported key facts, dates, archive references, image numbers and credits beside the preview. Open related records and transcription/translation panels without leaving the reader. Missing metadata is labeled rather than invented; uncertain words retain their markers.
- Switch the timeline between Stories and All events. Supplied dated narratives appear alongside short factual event accounts; linked source images open the artifact reader. Person and event filters apply to both views.
- See each person’s nearest recorded relationship to the archive’s fixed starting person. Unknown sex uses neutral labels, and direct adoptive or foster links are qualified. Multiple connections can exist.
- Open Generation gaps from the homepage, a profile or the Research desk. Review up to eight generations, distinguishing recorded slots, distinct people, unresolved slots and cyclic blocks. Each missing parent of a named child shows a supplied next-record plan or a clearly labeled suggestion to identify a suitable collection.
- Copy a profile URL, search the people directory, play mapped residences and print profiles, gap summaries or the family book.

The builder excludes structured grade, path and informant metadata and commentary lines labeled with those terms from the HTML payload. It preserves transcriptions, translations, the original snapshot and source files. Historical prose mentioning a path or informant is retained. This filter recognizes labeled metadata, not arbitrary prose descriptions of research quality.

## Host the site

For a site other people will visit, start from a private or public [website edition](../modules/EDITIONS.md). It selects the audience, copies approved media and screens the result. The steps below cover hosting the ordinary atlas file.

1. Generate `FamilyTree.html` from the reviewed project snapshot as usual. Use `--maps off` if the publication requires omitting the noncommercial CShapes layers. See the map notice bundled with the atlas for reuse terms.
2. Copy the generated HTML to the hosting output directory as `index.html`. Copy linked photos and documents with the same relative directory structure. File names are case sensitive on many hosts.
3. Serve the directory over HTTPS. Profile URLs use fragments such as `/#person/P1`, so ordinary static hosting works without routing rewrites. Clipboard copying uses the browser clipboard API and provides instructions if unavailable.
4. Open the hosted site and check a profile, a document, an eight-generation fan and a mobile screen. HTML files must be served as `text/html`. A host-level Content Security Policy must permit the atlas's inline scripts and styles, or the hosting build must provide matching hashes. Allow same-origin frames for PDF previews, serve PDFs as `application/pdf`, and avoid forcing attachment downloads for documents intended to display inline.

Only publish files intended for visitors. Everything embedded in the HTML is downloadable, including living-person details and the remaining research data. Visibility controls that conceal items on screen are not access controls. Use a separate reviewed public snapshot or access protection when appropriate.

## Memorial and obituary research

The source directory also includes Matricula, Antenati, Geneteka, JRI-Poland, IrishGenealogy.ie, NLI parish registers and FreeBMD as place-based routing leads. Coverage and access must be checked per collection and period.

The research instructions explicitly check Find a Grave individual memorials and their Family Members listings. They track memorial IDs and source URLs, follow relevant linked relatives as leads, corroborate relationships, and preserve permitted headstone and obituary images with credits, source citations and links to every relevant person. The individual-source page links to the original memorial or publication when a safe `url` is supplied. Download permission and permission to publish a copy are tracked separately. The browser atlas itself does not crawl Find a Grave or download records.

## Suggested next improvements

| Priority | Improvement | Benefit |
|---|---|---|
| First | Individually edited biographies with attributed recollections and photo captions | Adds a personal voice beyond what can be generated from dates and links |
| Next | A guided family journey linking a person, timeline, map and documents | Turns exploration into a connected story |
| Next | A reviewed contribution form for memories, corrections and photographs | Lets relatives help enrich the archive without changing records directly |
| Later | Separate person URLs with generated page titles, previews and search indexing | Improves discoverability and link previews; fragment routes share one HTML document |
| Later | Image thumbnails, responsive image sizes and separate data chunks for large archives | Keeps a growing collection quick on phones |
| Later | Downloadable chart images and guided relationship comparisons | Makes sharing family connections easier |

Contribution uploads, accounts and moderation need a backend or hosted form service. The other ideas can be implemented within a static website build. These are proposed enhancements, not features included in this update.
