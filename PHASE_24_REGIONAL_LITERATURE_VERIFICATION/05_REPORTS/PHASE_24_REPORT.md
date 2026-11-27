# Phase 24 — Regional Literature Verification and Evidence Assessment

## Status
PASS_WITH_COVERAGE_LIMITATIONS. QA: PASS.

## Scope
- Phase23 regional review queue: 285 unique reference records.
- Citation-level Crossref searches completed for 271 references without DOI.
- Conservative Crossref identity screening: {'NOT_ACCEPTED_OR_NO_MATCH': 228, 'HIGH_CANDIDATE': 51, 'REVIEW_CANDIDATE': 6}.
- OpenAlex status: {'DOI_MATCH': 13, 'NOT_FOUND': 12, 'SEARCH_WEAK_MATCH': 5, 'DOI_MATCH_WITH_ABSTRACT_REJECTED': 1, 'SEARCH_HTTP_429': 254}. Unauthenticated search requests were limited by shared-budget 429 responses; these are explicitly retained as unresolved rather than treated as negative matches.
- Abstracts available after enrichment: 28.
- Manually verified source records: 15.
- Source-level evidence claims: 15.
- Explicit species-name crosswalk rows: 30; exact matches to Phase22 taxonomy register: 9; the remaining 21 are literal-name mismatches/unresolved, not evidence of absence or non-occurrence (synonyms and different taxonomic usages may explain them).

## Manually verified evidence highlights

### Syria
- Syrian coastal longhorn beetles: a 2015 survey reports 51 species and 10 subspecies from 1,224 specimens collected at 173 sites during 2011-2014, including nine first records for Syria.
- A 2016 follow-up reports two additional first national records for the Syrian coastal region.
- A 1996 Syria herpetofauna paper provides zoogeographic synthesis and additional records; its abstract contains a count/list inconsistency, so the disputed total is not repeated.
- A 2007 herpetofauna paper reports additional Syrian localities for two amphibians and fourteen reptiles and discusses habitat and reptile trade.

### Jordan
- Badia region (1999): 40 amphibian and reptile species reported from eastern Jordan, with locality records and ecological description.
- Dibbeen Nature Reserve (2009): 21 species recorded in a survey; the complete publisher PDF was downloaded under CC BY 4.0 and text-extracted. The field survey ran 14 April-12 May 2005.
- Klapperich collection (2004): 548 specimens collected during 1961-1970, representing 35 species/subspecies with locality records.
- Jordan herpetofauna review (2014): a national synthesis, not a new survey, with threat categories.
- Terrestrial gastropod checklist (2015): 45 species and ten first records for Jordan.
- Amphibian morphometrics paper (2010): 340 preserved specimens and five species discussed.
- Lizard distribution/ecology chapter (1998) and 2001 atlas/field guide provide historical synthesis and reference context.

### Syria and Jordan together / wider Levant
- Kundrata et al. (2019) revise Lacon taxonomy and describe new species from Syria and Jordan. The abstract also corrects earlier misidentifications, demonstrating why taxonomic verification matters.
- Pickard-Cambridge (1872) is retained as historical taxonomic literature only.
- Lebanon-only herpetofaunal evidence is kept as neighbouring-country context and is not counted as Syria/Jordan evidence.

## Full-text handling
- One Dibbeen Nature Reserve paper was downloaded from the publisher endpoint and text-extracted; the source metadata identifies CC BY 4.0.
- A different PDF returned for the 1872 spider DOI was found to contain an unrelated menagerie article. It was rejected and deleted from this phase. No claims were taken from it.
- The Lacon publisher PDF requires subscription; only the publisher abstract was reviewed. Other linked public PDFs were identified but not downloaded in this phase.

## Interpretation safeguards
- Historical records, museum specimens, first national records, checklists and taxonomic descriptions are distinct evidence types.
- None of these sources alone proves current occupancy, abundance, population trend, habitat use or present conservation status.
- Regional and neighbouring-country sources remain separate from direct country-specific evidence.
- No species-absence conclusion is inferred from missing literature or missing GBIF records.

## Outputs
- 01_REFERENCE_TRIAGE/PHASE24_REFERENCE_VERIFICATION_REGISTER.csv
- 02_FULLTEXT_DISCOVERY/PHASE24_OPENALEX_RAW_CACHE.jsonl
- 02_FULLTEXT_DISCOVERY/PHASE24_CROSSREF_SEARCH_CACHE.jsonl
- 02_FULLTEXT_DISCOVERY/PHASE24_CROSSREF_CITATION_SEARCH.csv
- 02_FULLTEXT_DISCOVERY/PHASE24_OPEN_ACCESS_FULLTEXT_DISCOVERY.csv
- 02_FULLTEXT_DISCOVERY/VERIFIED_OA/DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_CC_BY_4.0.pdf
- 02_FULLTEXT_DISCOVERY/VERIFIED_OA/DAMHOUREYEH_ET_AL_2009_DIBBEEN_JORDAN_EXTRACTED_TEXT.txt
- 03_EVIDENCE_ASSESSMENT/PHASE24_REGIONAL_EVIDENCE_ASSESSMENT.csv
- 03_EVIDENCE_ASSESSMENT/PHASE24_MANUALLY_VERIFIED_SOURCES.csv
- 03_EVIDENCE_ASSESSMENT/PHASE24_SOURCE_EVIDENCE_CLAIMS.csv
- 04_TAXON_LINKAGE/PHASE24_EXPLICIT_TAXON_NAME_CROSSWALK.csv
- 05_REPORTS/PHASE24_SOURCE_REGISTER.csv
- 05_REPORTS/PHASE24_SUMMARY.json
- 00_CONTROL/PHASE24_QA.json

## Integrity
Phase23 SHA-256 manifest (14 entries) verified before and after Phase24. No Phase23 files were modified.
