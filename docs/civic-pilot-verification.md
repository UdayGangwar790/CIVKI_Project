# CVKI pilot verification

## Completed checks

| Check | Result |
| --- | --- |
| Vite production build | Passed. The main JavaScript bundle triggers Vite's size warning. |
| Frontend lint | Passed with existing React effect warnings. |
| Focused backend regression run | 79 passed and one live-MongoDB test skipped. Covered M1.13 provider parity, model registry, detection upload API, complaint API, GIS, and product workflows. |
| Final focused API suite with a MongoDB test double | 66 passed. Covered registration, profile updates, password changes, case creation, photo authorization, citizen isolation, directory role enforcement, model status compatibility, and security checks. |
| Browser smoke checks | Desktop at 1440 px and mobile at 390 px. Checked landing layout, registration form, a manual garbage draft, and the official directory. |
| Mobile workflow with a MongoDB test double | Passed signup, profile edit, a manual drain report with a photo, photo retrieval, and case map. Geocoding was supplied by a controlled fixture. |
| MuRIL offline smoke check | Original weights loaded and produced category, severity, and risk results. The sample returned the `uncertain` status. |
| Hosted Render and Atlas smoke check | The Free service is live at [cvki-demo.onrender.com](https://cvki-demo.onrender.com/). The readiness endpoint reported Atlas available, and the deployed browser rendered the homepage and created an editable complaint draft. |
| Hosted API persistence and access check | A synthetic account registered and signed in. Test report `CVKI-20261216-186330` and its synthetic photo were still available after logout and a fresh login. The photo checksum matched, the report appeared in history and on the map, and anonymous photo access returned HTTP 401. |
| Hosted signed-in browser | A second synthetic account created report `CVKI-20261216-5F2351`. The report appeared on the dashboard after a fresh login. The citizen was denied admin access and could not view the other account's photo. |
| Hosted duplicate privacy | Two synthetic citizens reproduced a duplicate on `403f263`. Duplicate check, report creation, case detail, and notifications did not expose the other reporter's case reference. The focused regression suite passed 117 tests, and GitHub CI passed with MongoDB. |
| Hosted five-category acceptance | Passed draft, save, case details, status, history, and map for all five manual categories after signing in again. English, Hindi, and Hinglish drafts were exercised. Each test report retained `not_submitted` for external submission. |
| Hosted admin analytics | A scoped, temporary admin account received real Atlas aggregates containing all five categories. The account was restored to `citizen`, and both the admin access probe and analytics returned HTTP 403 after a fresh sign-in. Browser rendering of the admin analytics page remains unverified. |
| M1.13 CPU export | The frozen PyTorch checkpoint and the ONNX export produced matching classes, counts, box coordinates, and four-decimal confidence for 24 sampled validation images. Local API checks exercised annotated detection, complaint drafting, report creation, case status, history, and map for all three model classes. |

The five-category acceptance run used the following synthetic pilot records.

| Category | Reference |
| --- | --- |
| Open or damaged manhole | `CVKI-20261216-BC063C` |
| Damaged or missing road sign | `CVKI-20261216-1329B7` |
| Road waterlogging | `CVKI-20261216-58F93F` |
| Garbage overflow or illegal dumping | `CVKI-20261216-A151E2` |
| Open or blocked drain | `CVKI-20261216-3BBC41` |

## Release gates

The exploratory backend run with a MongoDB test double passed 1,141 tests and failed 51 before the final compatibility fixes. Failures included unsupported MongoDB aggregation operators in the test double, disabled external and NLP services, legacy NLP signal expectations, and unresolved research artifact paths and checksums. Historic research assets were preserved. This run does not qualify as production acceptance.

The deployed Docker build and Atlas persistence passed the hosted smoke checks above. The analytics checks identified a legacy category filter that rejected garbage and drains. Staff case search, maps, analytics, and CSV export now use the report taxonomy for query validation and still accept the legacy `other_civic_issue` bucket. The analytics regression covers the two newly accepted filter values.

AI inference for garbage overflow and open or blocked drains is deferred until after the paper. Both categories support manual reports. The paper prototype uses the original three-class M1.13 detector. MuRIL remains available in the full local environment. Measured monthly hosting cost is pending.

The isolated `cvki-demo` pilot uses a Render Docker Free service and the `cvki_demo` database on a Free Atlas cluster.

## Paper prototype acceptance (December 2026)

- Hosted mobile Chromium: registered a synthetic citizen, ran the original M1.13 manhole detector on a validation photo, supplied simulated GPS coordinates, generated and edited a draft, and saved the report and photo to Atlas. Case `CVKI-20261220-7AADA9` was accessible in the dashboard, case detail, status and personal map after a fresh login. Profile editing, official directory retrieval, logout, anonymous photo denial and citizen admin-access denial also passed.
- All three AI classes previously produced matching top-class results from file upload and simulated camera input on the hosted inference API. The multilingual browser suite covers all 23 available locales, including Urdu, and exercises the camera workflow in each.
- A report-generation regression now prevents replacing or analyzing evidence during draft generation or case creation. Late intelligence responses are ignored after an inspection reset or a subsequent draft request.
- Staff browser acceptance uses synthetic API fixtures for dashboard metrics, analytics CSV, the authority status workflow and cross-role denial. The CI suite additionally exercises staff permissions, assignment, status transitions, maps, notifications, and audit controls against its isolated MongoDB service.
- The paper scope excludes training the two additional AI classes, physical camera verification, native-language editorial review, public government filing, and production-scale acceptance.
