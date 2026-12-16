# CVKI pilot acceptance and handover

The hosted pilot supports a complete manual citizen report flow. It runs the core Vite, FastAPI, and MongoDB workload on Render and Atlas Free. Review the remaining release gates before relying on it for public operations.

- [Live website](https://cvki-demo.onrender.com/) and [grievance directory](https://cvki-demo.onrender.com/directory)
- [API documentation](https://cvki-demo.onrender.com/docs), [OpenAPI contract](https://cvki-demo.onrender.com/openapi.json), and [readiness](https://cvki-demo.onrender.com/api/health/ready)
- [Source branch](https://github.com/UdayGangwar790/CIVKI_Project/tree/codex/cvki-transformation) and [CI for the deployed staff filters](https://github.com/UdayGangwar790/CIVKI_Project/actions/runs/49763266788)

| Acceptance criterion | Status | Evidence or remaining check |
| --- | --- | --- |
| Professional frontend | Verified | The hosted browser rendered the redesigned landing page, reporting flow, profile, and directory. |
| Responsive layout | Verified for tested screens | Desktop and mobile browser smoke checks covered 1440 px and 390 px. The full mobile admin workflow remains outside that coverage. |
| Registration | Verified | Synthetic citizen accounts were created on the public pilot. |
| Login | Verified | Fresh sign-ins worked and retrieved saved reports. |
| Profile management | Verified | Preferred language and locality changes persisted across sign-ins. Password change passed in focused API tests. |
| Five civic categories | Verified | Draft, create, detail, status, history, and map passed on the live API for all five manual categories. |
| M1.13 preservation | Verified locally | The original three classes and checkpoint checksum are documented. PyTorch and ONNX inference matched on 24 sampled validation photos. |
| MuRIL preservation and integration | Verified locally | Original weights loaded and produced the documented smoke-test output. Public inference remains disabled on the Free pilot. |
| New garbage and drain AI | Deferred until after the paper | Both categories stay available for manual reports. Dataset candidates and remaining validation work are documented. |
| Complaint reporting | Verified | Cases and a synthetic JPEG persisted in Atlas. A citizen could retrieve their own photo after a fresh sign-in. |
| Official government links | Verified for tested destinations | The hosted directory links to CPGRAMS and Uttar Pradesh Jansunwai. Synthetic reports retained external status `not_submitted`. |
| Maps and GIS | Verified for report mapping | All five hosted reports appeared in the signed-in report map data. The mobile rendering check used a controlled geocoding fixture. |
| Admin dashboard | Partially verified | Live admin access and analytics succeeded through the API. Browser rendering and live write workflows have separate checks. |
| Analytics from actual records | Verified | Live Atlas aggregates included all five categories. CI with MongoDB covered garbage and drain filtering. |
| Backend and database | Verified | Readiness returned HTTP 200. Synthetic profiles, reports, and photo evidence persisted. |
| Security checks | Verified for tested controls | Citizen and anonymous access denials, cross-account photo access, duplicate privacy, and temporary role rollback passed. |
| Tests and documented failures | Documented | Frontend and MongoDB CI passed. The earlier exploratory suite had failures under a database test double, recorded in the verification report. |
| Public frontend | Verified | Render serves the web app over HTTPS. |
| Public backend | Verified | The same HTTPS origin serves FastAPI health and application routes. |
| End-to-end workflows | Partially verified | Hosted citizen acceptance passed. Full live staff writes and production-scale acceptance remain pending. |
| Actual monthly cost and free-tier limits | Partially verified | Free plans are in use. The deployment guide documents the expected cost within quotas. A full billing-cycle measurement remains pending. |

## Project references

- [Installation, environment, web architecture, and usage](../README.md)
- [Render deployment, environment settings, model limitations, and cost assumptions](civic-pilot-deployment.md)
- [Test results and hosted synthetic case references](civic-pilot-verification.md)
- [New vision dataset review and evaluation protocol](civic-vision-data-review.md)
- [Baseline architecture](m12_final_architecture.md) and [baseline security report](m12_security_audit.md)
