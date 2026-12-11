# Seven12 issue labels

Reference map checked 8 December 2026. Resolve exact IDs against `list_issue_labels(team, includeGroups=true, includeArchived=false)` at the point of use. The Product Team has workspace labels plus four team-specific platform labels in the `Enviornment` group. Follow pagination. `app` and `area` are single-select axes; `Enviornment` is multi-select. Apply their children, never the group itself. Project and initiative labels have separate catalogs, both empty in this snapshot.

Seven12's guide calls for one applicable app and area on product issues. Choose the affected product and domain using the input and existing record. Ask when a material choice is ambiguous. For operational work, use its actual team convention. Example: a LandBnk parcel-search defect can map to `landbnk`, `search` and `Bug`. Creating a research document about sign-in does not imply the `documents` product area.

## App

| Label | Use |
| --- | --- |
| `landbnk` | Seven12’s primary LandBnk consumer app. |
| `townlab` | The internal TownLab map management system. |
| `towntiler` | The TownTiler desktop georeferencing tool. |
| `adminpanel` | The TPM Admin Panel used for user, subscription and support administration. |
| `tpmmobile` | The legacy TPM Mobile Ionic app, including migration work specific to that app. |
| `groundrule` | The GroundRule web app for GDCR and FSI planning analysis. |
| `myland` | The MyLand GIS land bank and parcel portfolio app. |

## Area

| Label | Use |
| --- | --- |
| `maps` | Map layers, tiles, development plans, town planning schemes, village maps and map delivery. |
| `content` | Notices, news, RERA records, project listings and editorial content. |
| `subscriptions` | Plans, entitlements, billing, payment providers and renewals. |
| `documents` | Product functionality for requesting, extracting, summarizing or storing land documents. |
| `identity` | Sign-in, sessions, roles and access control. |
| `search` | Location or parcel search, including the Typesense search service. |
| `jantri` | Jantri or circle rates and land valuation context. |
| `geotag` | Site photos, geotagged media, measurement and land-unit conversion. |
| `advisory` | Expert advice and consultation concepts. |
| `parcels` | Parcel information, saved parcels, sharing and portfolios. |
| `gdcr` | FSI, zoning, setbacks and regulatory calculations. |

## Environment

The group is spelled `Enviornment` in Linear; use the live name. It is multi-select: apply every platform where the failure was observed. It matters most on bugs, because the same Firestore data is shared with TownPlanMap and a report without the platform is hard to act on.

| Label | Use |
| --- | --- |
| `Mobile-Android` | Observed in the Android app. |
| `Mobile-iOS` | Observed in the iOS app. |
| `Web-Desktop` | Observed in a desktop browser. |
| `Web-Mobile` | Observed in a mobile browser. |

Take the platform from the report, recording or reporter. If it is unknown, ask together with any other missing bug detail; do not guess it.

## Ungrouped

| Label | Use |
| --- | --- |
| `Bug` | Behavior fails an agreed requirement or previously working behavior regresses. |
| `Improvement` | An enhancement to an existing capability. Confirm the current team convention before adding it. |
| `Feature` | A new product capability. Confirm the current team convention before adding it. |
| `research` | A product hypothesis, recurring pattern or unvalidated concept to investigate. |
| `debt` | Technical debt the team intends to track or pay down. |
| `chore` | Routine maintenance, upgrades and operational engineering work. |
| `KB` | Knowledge Bank, help centre, escalation matrix, support bot or agent console work. |
| `VoC` | Voice of Customer work, such as collecting or synthesizing customer feedback. |
| `HR Admin` | Hiring and employee experience work. |
| `Admin` | Asset management, equipment and related handovers. |

**Existing assignments.** The workspace guide lists removal of `Feature` and `Improvement` as an open task; both were still assigned when this map was checked. Preserve them on existing records. Before adding either to new work, consult the live rule or template. A catalog entry establishes availability, not a decision to use it. When updating an existing issue, show label changes, including which child a single-select replacement displaces, and preserve unrelated labels. A new or renamed label merits a catalog refresh; changing the taxonomy itself requires a separate user request.
