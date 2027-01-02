# Section summaries need body text

## EPIC-PDFV4-002, Item 6

The existing indexer passes the text after the heading and before the next indexed heading to the summary command. In the local 2025 Araiinejad and Shirvan extraction, sections 2, 2.6, 3 and 4 contain no body text. The heading and subsection links already let a reader navigate these sections.

[INHERITED] Omit a summary for a short section. Keep the existing route for substantive sections. Preserve section numbers, titles, line numbers, child lists and the source checksum.

[AGENT] Count at least 50 characters after normalizing whitespace and excluding a repeated title, Markdown headings, standalone image links and dividers. Count the actual 500-line excerpt before adding the truncation notice. Leave the original excerpt intact when calling the summary command. Skip without launching a process if the excerpt is too short.

Use mock responses throughout. Review the six existing local Markdown extractions without writing to them or calling an external service.

## Results

Fourteen of the 15 new tests failed before the change. All 126 checks across section summaries, index handling and the extraction CLI passed afterward. These include the 49 and 50 character boundary, numbered and unnumbered headings, image-only excerpts, truncation and a repeat run with no source change.

An offline check used copies of the six local fusion-tea test extractions. For each document, generate a plain index first and save its parsed section map. Force a second index with summaries enabled and a fixed subprocess response. Compare the complete maps and count the inserted responses. Araiinejad and Shirvan kept 25 entries and requested 21 summaries. Waganer kept 84 entries and requested 78. Delene, Hawker, Hsu and Swanson requested all 12, 4, 5 and 21 respectively. All 151 entries retained their numbers, titles and line ranges. The summary command received 141 requests. No remote model was used. Summary quality on longer sections remains unmeasured.

[AGENT] Use force to rebuild an existing index with bad summaries. An unchanged source continues to use its cached index by default.

The unpaid suite passed 3,700 tests. The 65 generator examples also passed with SYSML_CODEGEN set to the sibling tool. Both sibling citation checks passed in the main checkout after verifying identical test and register files. One external CATF model is unavailable. The 17 slow or corpus cases were excluded.
