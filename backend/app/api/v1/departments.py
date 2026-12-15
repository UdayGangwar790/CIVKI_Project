from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator
from pymongo.errors import PyMongoError

from app.api.deps import AuthenticatedUser, require_role
from app.core.database import get_database
from app.models.roles import UserRole

router = APIRouter()
COLLECTION = "department_directory"


class DirectoryEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    slug: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{2,63}$")
    name: str = Field(min_length=2, max_length=120)
    scope: str = Field(min_length=2, max_length=160)
    state: str | None = Field(default=None, min_length=2, max_length=80)
    city: str | None = Field(default=None, min_length=2, max_length=80)
    portal_url: AnyHttpUrl
    source_url: AnyHttpUrl
    checked_on: date

    @field_validator("portal_url", "source_url")
    @classmethod
    def require_official_https(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        host = value.host or ""
        if (
            value.scheme != "https" or value.port != 443 or value.username or value.password
            or not host.endswith((".gov.in", ".nic.in"))
        ):
            raise ValueError("Use an official HTTPS .gov.in or .nic.in URL.")
        return value

SEED = (
    DirectoryEntry(slug="up-jansunwai", name="Uttar Pradesh Jansunwai", scope="Uttar Pradesh state grievance portal",
                   state="Uttar Pradesh", portal_url="https://jansunwai.up.nic.in/",
                   source_url="https://jansunwai.up.nic.in/", checked_on=date(2026, 12, 15)),
    DirectoryEntry(slug="cpgrams", name="CPGRAMS", scope="Government of India public grievance portal",
                   portal_url="https://pgportal.gov.in/", source_url="https://pgportal.gov.in/",
                   checked_on=date(2026, 12, 15)),
    DirectoryEntry(slug="modinagar-municipal-council", name="Nagar Palika Parishad, Modinagar",
                   scope="Municipal council listed by Ghaziabad district. Confirm the exact department before filing through Jansunwai.",
                   state="Uttar Pradesh", city="Modinagar", portal_url="https://jansunwai.up.nic.in/",
                   source_url="https://ghaziabad.nic.in/en/public-utility/nagar-palika-parishad-modinagar/",
                   checked_on=date(2026, 12, 15)),
    DirectoryEntry(slug="muradnagar-municipal-council", name="Nagar Palika Parishad, Muradnagar",
                   scope="Municipal council listed by Ghaziabad district. Confirm the exact department before filing through Jansunwai.",
                   state="Uttar Pradesh", city="Muradnagar", portal_url="https://jansunwai.up.nic.in/",
                   source_url="https://ghaziabad.nic.in/en/public-utility/nagar-palika-parishad-muradnagar/",
                   checked_on=date(2026, 12, 15)),
)


@router.get("", response_model=list[DirectoryEntry])
async def list_departments(
    state: str | None = Query(default=None, max_length=80),
    city: str | None = Query(default=None, max_length=80),
) -> list[DirectoryEntry]:
    entries = {entry.slug: entry for entry in SEED}
    db = get_database()
    if db is not None:
        try:
            docs = await db[COLLECTION].find({}, {"_id": 0}).sort("slug", 1).limit(200).to_list(length=200)
            for document in docs:
                entry = DirectoryEntry.model_validate(document)
                entries[entry.slug] = entry
        except PyMongoError:
            pass  # Verified seed entries remain available during database outages.
    return [
        entry for entry in entries.values()
        if (not state or not entry.state or entry.state.casefold() == state.strip().casefold())
        and (not city or not entry.city or entry.city.casefold() == city.strip().casefold())
    ]


@router.put("/{slug}", response_model=DirectoryEntry)
async def save_department(
    slug: str,
    entry: DirectoryEntry,
    _: AuthenticatedUser = Depends(require_role(UserRole.ADMIN)),
) -> DirectoryEntry:
    if slug != entry.slug:
        raise HTTPException(422, "Directory entry identifiers must match.")
    if entry.checked_on > datetime.now(timezone.utc).date():
        raise HTTPException(422, "Verification date cannot be in the future.")
    db = get_database()
    if db is None:
        raise HTTPException(503, "Directory storage is unavailable.")
    try:
        await db[COLLECTION].replace_one({"_id": slug}, entry.model_dump(mode="json"), upsert=True)
    except PyMongoError as exc:
        raise HTTPException(503, "Directory storage is unavailable.") from exc
    return entry
