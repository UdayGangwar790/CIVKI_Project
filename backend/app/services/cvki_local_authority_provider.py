from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re

import pandas as pd

from app.schemas.authority import AuthorityEvidence, AuthorityParty, OfficialSourceRecord
from app.services.authority import AuthorityLookup, AuthoritySourceProvider


DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "gis"

DATASETS = (
    DATA_DIR / "CVKI_Modinagar_Road_Jurisdiction_FINAL.xlsx",
    DATA_DIR / "CVKI_Muradnagar_Road_Jurisdiction_FINAL.xlsx",
)


def normalize(value: object) -> str:
    if value is None or pd.isna(value):
        return ""

    text = str(value).strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class CVKILocalAuthorityProvider(AuthoritySourceProvider):
    """
    Local CVKI authority dataset provider.

    Uses the prepared Modinagar and Muradnagar authority datasets.
    It provides authority intelligence from the dataset but does not
    enable GPS auto-routing unless geometry is explicitly verified.
    """

    def __init__(self) -> None:
        self.records: list[dict] = []
        self._load_datasets()

    def _load_datasets(self) -> None:
        for path in DATASETS:
            if not path.exists():
                continue

            df = pd.read_excel(path)

            for _, row in df.iterrows():
                record = {
                    str(k): (None if pd.isna(v) else v)
                    for k, v in row.to_dict().items()
                }

                record["_normalized_road"] = normalize(
                    record.get("normalized_road_name")
                    or record.get("road_name")
                    or record.get("road")
                )

                aliases = normalize(record.get("road_aliases"))
                record["_normalized_aliases"] = aliases

                self.records.append(record)

    def supports_location(
        self,
        *,
        latitude: float,
        longitude: float,
        context: dict[str, str | None],
    ) -> bool:
        return self._find_record(context) is not None

    def _find_record(
        self,
        context: dict[str, str | None],
    ) -> dict | None:
        road = normalize(context.get("road"))

        if not road:
            return None

        exact_matches = [
            record
            for record in self.records
            if record.get("_normalized_road") == road
        ]

        if exact_matches:
            return exact_matches[0]

        for record in self.records:
            aliases = record.get("_normalized_aliases", "")
            if aliases and (
                road in aliases
                or aliases in road
            ):
                return record

        for record in self.records:
            name = record.get("_normalized_road", "")
            if name and (name in road or road in name):
                return record

        return None

    def lookup(
        self,
        *,
        latitude: float,
        longitude: float,
        context: dict[str, str | None],
    ) -> AuthorityLookup | None:

        record = self._find_record(context)

        if record is None:
            return None

        now = datetime.now(timezone.utc)

        road_name = (
            record.get("normalized_road_name")
            or record.get("road_name")
            or record.get("road")
            or context.get("road")
            or "Unknown road"
        )

        road_id = (
            record.get("canonical_road_id")
            or record.get("road_id")
            or "unknown"
        )

        road_owner = record.get("road_owner")
        maintenance = record.get("maintaining_authority")
        contractor = record.get("builder_or_contractor")
        responsible_department = record.get("responsible_department")

        evidence = []

        evidence.append(
            AuthorityEvidence(
                source_name="CVKI Authority Dataset",
                source_type="public_works_record",
                reference=str(road_id),
                claim=f"Road matched to CVKI authority dataset record for {road_name}.",
                source_url=None,
                source_id="cvki_local_authority_dataset",
                source_domain=None,
                retrieved_at=now,
                freshness="unknown",
                matched_attribute="road",
                verification_state="verified",
                explanation=(
                    f"Reported road matched to CVKI authority dataset record "
                    f"{road_id} for {road_name}."
                ),
            )
        )
        if road_owner:
            evidence.append(
                AuthorityEvidence(
                    source_name="CVKI Authority Dataset",
                    source_type="public_works_record",
                    reference=str(road_id),
                    claim=f"Road owner recorded as {road_owner}.",
                    source_url=None,
                    source_id="cvki_local_authority_dataset",
                    source_domain=None,
                    retrieved_at=now,
                    freshness="unknown",
                    matched_attribute="road_owner",
                    verification_state=(
                        "verified"
                        if str(record.get("authority_confidence", "")).lower()
                        == "high"
                        else "not_verified"
                    ),
                    explanation=f"CVKI authority dataset record for {road_name}.",
                )
            )

        if maintenance:
            evidence.append(
                AuthorityEvidence(
                    source_name="CVKI Authority Dataset",
                    source_type="public_works_record",
                    reference=str(road_id),
                    claim=f"Maintenance authority recorded as {maintenance}.",
                    source_url=None,
                    source_id="cvki_local_authority_dataset",
                    source_domain=None,
                    retrieved_at=now,
                    freshness="unknown",
                    matched_attribute="maintenance_authority",
                    verification_state=(
                        "verified"
                        if str(record.get("authority_confidence", "")).lower()
                        == "high"
                        else "not_verified"
                    ),
                    explanation=f"CVKI authority dataset record for {road_name}.",
                )
            )

        if contractor:
            evidence.append(
                AuthorityEvidence(
                    source_name="CVKI Authority Dataset",
                    source_type="public_works_record",
                    reference=str(road_id),
                    claim=f"Builder/contractor recorded as {contractor}.",
                    source_url=None,
                    source_id="cvki_local_authority_dataset",
                    source_domain=None,
                    retrieved_at=now,
                    freshness="unknown",
                    matched_attribute="builder_or_contractor",
                    verification_state=(
                        "verified"
                        if str(record.get("authority_confidence", "")).lower()
                        == "high"
                        else "not_verified"
                    ),
                    explanation=f"CVKI authority dataset record for {road_name}.",
                )
            )

        sources = (
            OfficialSourceRecord(
                source_id="cvki_local_authority_dataset",
                source_name="CVKI Local Road Jurisdiction Dataset",
                source_type="public_works_record",
                organization="CVKI",
                base_url=None,
                allowed_domain=None,
                jurisdiction_scope="modinagar_muradnagar",
                supported_roles=[
                    "road_owner",
                    "maintenance_authority",
                    "builder_or_contractor",
                ],
                supported_road_types=["road"],
                refresh_policy_days=30,
                active=True,
                last_verified_at=now,
                source_url=None,
                source_domain=None,
                retrieved_at=now,
                evidence_summary=f"CVKI authority dataset record for {road_name}.",
                supported_fields=[
                    "road",
                    "road_owner",
                    "maintenance_authority",
                    "builder_or_contractor",
                ],
            ),
        )

        return AuthorityLookup(
            road_owner=(
                AuthorityParty(
                    name=str(road_owner),
                    type="road_owner",
                    source="CVKI Local Road Jurisdiction Dataset",
                    official_portal_url=None,
                )
                if road_owner
                else None
            ),
            responsible_department=(
                str(responsible_department)
                if responsible_department
                else None
            ),
            maintenance_authority=(
                AuthorityParty(
                    name=str(maintenance),
                    type="maintenance_authority",
                    source="CVKI Local Road Jurisdiction Dataset",
                    official_portal_url=None,
                )
                if maintenance
                else None
            ),
            builder_or_contractor=(
                AuthorityParty(
                    name=str(contractor),
                    type="builder_or_contractor",
                    source="CVKI Local Road Jurisdiction Dataset",
                    official_portal_url=None,
                )
                if contractor
                else None
            ),
            evidence=tuple(evidence),
            sources=sources,
            resolved_at=now,
            resolution_message=(
                f"Authority matched from CVKI local dataset for {road_name} "
                f"({road_id}). GPS auto-routing remains disabled unless "
                f"road geometry is verified."
            ),
            source_status="local_dataset",
            freshness="unknown",
            conflicts=(),
        )

