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

## Release gates

The exploratory backend run with a MongoDB test double passed 1,141 tests and failed 51 before the final compatibility fixes. Failures included unsupported MongoDB aggregation operators in the test double, disabled external and NLP services, legacy NLP signal expectations, and unresolved research artifact paths and checksums. Historic research assets were preserved. This run does not qualify as production acceptance.

The branch includes CI for real MongoDB coverage, including persistence, photo access, and admin analytics. The deployed Docker build and Atlas persistence passed the smoke checks listed above. The disposable browser account was briefly promoted in `cvki_demo` and its `citizen` role was verified after restoration. The browser session expired before the live admin analytics could be verified.

AI inference for garbage overflow and open or blocked drains remains pending licensed training data and independent validation. Both categories support manual reports. The default free-tier deployment config disables both frozen inference services to fit the core web/API workload. Public model hosting and measured monthly cost are pending.

The isolated `cvki-demo` pilot uses a Render Docker Free service and the `cvki_demo` database on a Free Atlas cluster.
