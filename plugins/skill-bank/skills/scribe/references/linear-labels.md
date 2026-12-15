# Seven12 issue labels

Reference map checked 15 December 2026. Resolve exact IDs against `list_issue_labels(team, includeGroups=true, includeArchived=false)` at the point of use. The Product Team has workspace labels plus four team-specific platform labels in the `Enviornment` group. Follow pagination. `app` and `area` are single-select axes; `Enviornment` is multi-select. Apply their children, never the group itself. A label with `retiredAt` cannot be applied. Project and initiative labels have separate catalogs, both empty in this snapshot.

## Required label set

Every product ticket scribe creates or enriches carries:

| Axis | How many | Choose from |
| --- | --- | --- |
| App | Exactly one | The [App](#app) group. |
| Area | Exactly one | The [Area](#area) group. |
| Kind | Exactly one | `Bug`, `Improvement`, `Feature`, `research`, `debt` or `chore`, matching the template used. |
| Environment | Each affected platform, for bugs | The [Environment](#environment) group, when the source names or shows the platform. |

Choose the affected product and domain from the input, the existing record and any traced code. When one choice is a genuine toss-up, propose the likelier label with its reason and ask in the same message; do not drop the axis. For operational work (`KB`, `VoC`, `HR Admin`, `Admin`), use that team's actual convention instead of app and area. Example: a LandBnk parcel-search defect seen on Android maps to `landbnk`, `search`, `Bug` and `Mobile-Android`. Creating a research document about sign-in does not imply the `documents` product area.

On create, pass the full set in `labels` (the template's own labels merge in). On update, use `addLabels` and `removeLabels` so unrelated labels survive. Send label names; switch to the IDs from the live catalog when a name matches more than one label.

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
| `Improvement` | An enhancement to an existing capability. |
| `Feature` | A new product capability. |
| `research` | A product hypothesis, recurring pattern or unvalidated concept to investigate. |
| `debt` | Technical debt the team intends to track or pay down. |
| `chore` | Routine maintenance, upgrades and operational engineering work. |
| `KB` | Knowledge Bank, help centre, escalation matrix, support bot or agent console work. |
| `VoC` | Voice of Customer work, such as collecting or synthesizing customer feedback. |
| `HR Admin` | Hiring and employee experience work. |
| `Admin` | Asset management, equipment and related handovers. |

**Kind labels.** The workspace guide lists removal of `Feature` and `Improvement` as an open task, but both are active in the live catalog. Apply them as the kind label while they are active. If the live catalog shows either as retired, or the live guide has adopted a replacement, follow that instead and say so in the proposal. When updating an existing ticket, show label changes, including which child a single-select replacement displaces, and preserve unrelated labels. A new or renamed label merits a catalog refresh; changing the taxonomy itself requires a separate user request.
