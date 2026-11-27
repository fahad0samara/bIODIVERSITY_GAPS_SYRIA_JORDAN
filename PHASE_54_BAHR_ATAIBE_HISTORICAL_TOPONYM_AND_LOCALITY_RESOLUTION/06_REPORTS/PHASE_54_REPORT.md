# Phase 54 — Bahr Ataibe Historical Toponym and Locality Resolution

**Status: PASS_WITH_SCOPE_LIMITATIONS**  
**Execution date:** 2026-11-26

## Objective
Resolve the historical geographic meaning of the MCZ locality string 'Bahr Ataibe 135-c' using primary literature, historical geographical descriptions, modern gazetteer features and independent collecting records, without changing the six target specimen records.

## Primary evidence recovered

### 1. Separate 1952 true-bug specimen
Kment & Jindra (2005), page 11, publish one male *Coranus (Coranus) aegyptius* from 'Syria: Bahr Ataibe env. (? = Bahrat-el-Atēbe near Dimashk)', collected 7–10 April 1952 by K. Christiansen. The paper identifies the material as from the American University of Beirut collection and the specimen as deposited in the National Museum, Prague (NMPC). The paper defines 'env.' as environs.

This is a separate Heteroptera/Reduviidae specimen, not one of the MCZ ant specimens. The authors' question mark and 'environs' qualifier must be retained.

### 2. Separate 1953 series 235-c
Hoberlandt (1983), page 103, publishes *Patapius spinosus* from 'Syria: Bahr Ataibe', 7–10 April 1953, locality number 235-c, comprising 18 males and 27 females, collected by K. Christiansen.

This is a separate Heteroptera/Leptopodidae series. It is not MCZ Ent 543980 (235-b), and it is not the six MCZ Ent 843621–843626 records (135-c).

### 3. Historical geography: lake basin versus village
Burton & Drake (1872), pages 237–240, discuss the Damascus lake basins. They describe the northern basin under variants Atêbe/Atabeh and distinguish the village Utaybah on the western plain. They also criticize certain map labels, including 'Bahrat el-Sharkiyah', as mapper terminology not used by local people.

Guthe/Fischer (1889), pages 260–263, use the form 'bahrat el-âtebe'. They describe the basin as periodic rather than perennial, note that water extent varies with rainfall and season, and state that the lake outline on their map was drawn from Porter and remained provisional.

Together, these sources support a historical locality interpretation in which 'Bahr Ataibe' is associated with the Bahrat el-Atêbe lake basin near Damascus. They do not define a fixed shoreline or a specimen-level point.

### 4. Modern gazetteer separation
GeoNames records two distinct features:

| Feature | GeoNames ID | Coordinates (WGS84) | Feature type |
|---|---:|---:|---|
| Buḩayrat al ‘Utaybah | 162763 | 33.52516 N, 36.63128 E | Intermittent lake |
| ‘Utaybah | 162764 | 33.485064 N, 36.608595 E | Populated place |

The two gazetteer points are approximately 4.93 km apart. GeoNames lists historical-name variants for both, including Bahr el Aateïbé and Bahret el ‘Ateibe for the lake, and El Ateibe/Ateibeh for the village.

These are modern gazetteer reference points only. The lake point is not a surveyed shoreline centroid; the village point is not the lake. Neither point is assigned to any specimen.

### 5. Collector context
Christiansen (1958), *Psyche* 65, pages 59–80, records K. Christiansen's collection localities across Lebanon and western Syria, including Wadi Jahnam in NW Tripoli Province in July 1952 and Latakia oak grove below the Turkish border in August 1953. This corroborates regional collecting activity by K. Christiansen in the relevant period, but the inspected Part III does not report Bahr Ataibe or identify MCZ 135-c.

## Evidence separation

| Evidence entity | Taxon | Date | Series / record | Decision |
|---|---|---|---|---|
| 1952 NMPC/AUB specimen | *Coranus aegyptius* | 7–10 Apr 1952 | One male; K. Christiansen | Separate true-bug record |
| 1953 published series | *Patapius spinosus* | 7–10 Apr 1953 | 235-c; 18 males + 27 females | Separate true-bug series |
| MCZ Ent 543980 | *Tetramorium caespitum* | Not established here | 235-b; label imaged in Phase42 | Keep separate |
| MCZ Ent 843621–843626 | *Monomorium* sp. (genus-level in GBIF) | Not established | 135-c; six records | Unresolved target |

The repeated collector name and locality strengthen the historical context, but they do not establish that the 135-c records belong to either the 1952 or 1953 collection event. Nor does similarity among 135-c, 235-b and 235-c establish a shared collection lot.

## Georeferencing decision
- Historical locality interpretation: likely the environs of the Bahrat el-Atêbe / Buḩayrat al ‘Utaybah lake basin near Damascus.
- Exact micro-locality: unresolved.
- Lake point 33.52516, 36.63128: reference feature only.
- Village point 33.485064, 36.608595: distinct settlement reference only.
- No coordinate assigned to MCZ 135-c.
- No point-in-polygon reassessment or candidate-site reassignment performed.

## QA and preservation
- Phase53 upstream manifest entries audited: 94.
- Phase53 upstream SHA-256 failures: 0.
- Five primary PDFs downloaded and text-extracted: Kment & Jindra 2005; Hoberlandt 1983; Burton & Drake 1872; Guthe/Fischer 1889; Christiansen 1958.
- Two GeoNames records captured.
- Kumerloeve 1975 response from the workstation was HTML rather than a PDF; the raw response is retained and page 189 was checked through the public web PDF text.
- No prior phase files modified.
- No taxonomy, catalogue identity, coordinates, candidate links, priorities or field authorisations changed.
- No external contact sent.

## Source URLs
- Kment & Jindra 2005: https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf
- Hoberlandt 1983: https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf
- Burton & Drake 1872: https://tile.loc.gov/storage-services/service/gdc/gdclccn/05/00/35/18/v1/05003518v1/05003518v1.pdf
- Guthe/Fischer 1889: https://www.e-rara.ch/download/pdf/30847328.pdf
- Christiansen 1958: https://upload.wikimedia.org/wikipedia/commons/2/24/Psyche_%28IA_psyche656719581960camb%29.pdf
- GeoNames lake: https://www.geonames.org/162763/buhayrat-al-utaybah.html
- GeoNames village: https://www.geonames.org/162764/-utaybah.html
- Kumerloeve 1975: https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf
