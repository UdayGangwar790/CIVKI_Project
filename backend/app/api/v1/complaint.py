from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from app.api.deps import AuthenticatedUser, get_current_user
from app.schemas.complaint import ComplaintDraftRequest, ComplaintDraftResponse
from app.schemas.complaint_case import (
    ComplaintCase,
    ComplaintCaseCreateRequest,
    ComplaintCaseStatus,
    ComplaintHistoryResponse,
)
from app.schemas.provenance import CaseProvenanceResponse
from app.schemas.map_case import MapCasesResponse
from app.services.map_case import get_map_cases
from app.services.provenance_engine import provenance_engine
from app.services.complaint import UnsupportedIssueError, generate_complaint
from app.services.authority import (
    AuthorityProviderError,
    AuthorityProviderTimeout,
    resolve_authority_for_location,
)
from app.services.complaint_case import (
    ComplaintCaseDatabaseError,
    ComplaintCaseDuplicateError,
    ComplaintCaseNotFoundError,
    create_case,
    get_case,
    get_case_photo,
    get_case_status,
    get_user_cases,
)

from app.schemas.guidance import GovernmentGuidanceRequest, GovernmentGuidanceResponse
from app.services.guidance import generate_government_guidance
from app.schemas.duplicate import DuplicateCheckRequest, DuplicateCheckResponse
from app.services.duplicate import check_complaint_duplicate
from app.schemas.government_submission import (
    PrepareSubmissionResponse,
    SubmissionReadinessResponse,
)
from app.services.government_submission import (
    SubmissionBlockedError,
    SubmissionNotReadyError,
    check_submission_readiness,
    prepare_government_submission,
)
from app.schemas.case_status import CaseStatusUpdateRequest, CaseStatusUpdateResponse
from app.services.case_status import transition_case_status
from app.core.config import settings
from app.core.rate_limit import rate_limit_dependency
from app.services.report_photo import InvalidReportPhoto, normalize_report_photo

router = APIRouter()


def _case_for_reporter(case: ComplaintCase) -> ComplaintCase:
    duplicate = case.duplicate_analysis
    if duplicate is None:
        return case
    priority = case.priority_analysis
    if priority and duplicate.matched_reference_id:
        reference_note = f" (reference {duplicate.matched_reference_id})"
        priority = priority.model_copy(update={
            "reasons": [reason.replace(reference_note, "") for reason in priority.reasons],
        })
    return case.model_copy(update={
        "duplicate_analysis": duplicate.for_reporter(),
        "priority_analysis": priority,
    })


def _resolve_request_authority(location):
    try:
        return resolve_authority_for_location(location)
    except AuthorityProviderTimeout as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Authority source timed out.",
        ) from exc
    except AuthorityProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Authority information is temporarily unavailable.",
        ) from exc


@router.post("/draft", response_model=ComplaintDraftResponse, summary="Generate an editable civic complaint draft")
def create_complaint_draft(request: ComplaintDraftRequest) -> ComplaintDraftResponse:
    try:
        trusted_request = request.model_copy(
            update={"authority": _resolve_request_authority(request.location)}
        )
        return generate_complaint(trusted_request)
    except UnsupportedIssueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.post("/guidance", response_model=GovernmentGuidanceResponse, summary="Generate official government complaint portal guidance")
def get_complaint_guidance(request: GovernmentGuidanceRequest) -> GovernmentGuidanceResponse:
    trusted_request = request.model_copy(
        update={"authority": _resolve_request_authority(request.location)}
    )
    return generate_government_guidance(trusted_request)


@router.post(
    "/duplicate-check",
    response_model=DuplicateCheckResponse,
    summary="Detect duplicate or near-duplicate civic complaint cases",
    dependencies=[
        Depends(rate_limit_dependency(
            scope="duplicate_check",
            limit=settings.DUPLICATE_CHECK_RATE_LIMIT_REQUESTS,
            window_seconds=settings.DUPLICATE_CHECK_RATE_LIMIT_WINDOW_SECONDS,
        ))
    ],
)
async def check_duplicate_complaint_endpoint(
    request: DuplicateCheckRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> DuplicateCheckResponse:
    try:
        result = await check_complaint_duplicate(request, raise_on_db_error=True)
        return result if current_user.role == "admin" else result.for_reporter()
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable. Duplicate check failed.",
        )


@router.post(
    "/cases",
    response_model=ComplaintCase,
    summary="Create an internal CVKI complaint case",
    dependencies=[
        Depends(rate_limit_dependency(
            scope="complaint_creation",
            limit=settings.COMPLAINT_RATE_LIMIT_REQUESTS,
            window_seconds=settings.COMPLAINT_RATE_LIMIT_WINDOW_SECONDS,
        ))
    ],
)
async def create_complaint_case(
    request: ComplaintCaseCreateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> ComplaintCase:
    return await _persist_complaint_case(request, current_user)


@router.post(
    "/cases/with-photo",
    response_model=ComplaintCase,
    dependencies=[Depends(rate_limit_dependency(
        scope="complaint_creation",
        limit=settings.COMPLAINT_RATE_LIMIT_REQUESTS,
        window_seconds=settings.COMPLAINT_RATE_LIMIT_WINDOW_SECONDS,
    ))],
)
async def create_complaint_case_with_photo(
    report: str = Form(..., max_length=32_000),
    photo: UploadFile = File(...),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> ComplaintCase:
    try:
        request = ComplaintCaseCreateRequest.model_validate_json(report)
    except ValidationError as exc:
        raise HTTPException(422, "Review the report fields and try again.") from exc
    content = await photo.read(settings.MAX_IMAGE_UPLOAD_BYTES + 1)
    if len(content) > settings.MAX_IMAGE_UPLOAD_BYTES:
        raise HTTPException(413, "The evidence photo exceeds the upload limit.")
    try:
        image = await run_in_threadpool(normalize_report_photo, content)
    except InvalidReportPhoto as exc:
        raise HTTPException(422, str(exc)) from exc
    return await _persist_complaint_case(request, current_user, image)


@router.get("/cases/{reference_id}/photo", response_class=Response)
async def read_case_photo(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> Response:
    viewer_id = None if current_user.role == "admin" else current_user.user_id
    try:
        content = await get_case_photo(reference_id, viewer_id)
    except ComplaintCaseNotFoundError as exc:
        raise HTTPException(404, "Photo is unavailable.") from exc
    except ComplaintCaseDatabaseError as exc:
        raise HTTPException(503, "Photo storage is temporarily unavailable.") from exc
    return Response(content, media_type="image/jpeg", headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


async def _persist_complaint_case(
    request: ComplaintCaseCreateRequest,
    current_user: AuthenticatedUser,
    photo: bytes | None = None,
) -> ComplaintCase:
    try:
        # user_id is strictly derived from the authenticated JWT, never accepted from request body
        photo_kwargs = {"photo": photo} if photo is not None else {}
        new_case = await create_case(request, user_id=current_user.user_id, **photo_kwargs)
        try:
            from app.services.audit import AuditService
            await AuditService.record_event(
                action="case_created",
                result="success",
                actor_user_id=current_user.user_id,
                actor_role=current_user.role,
                resource_type="case",
                resource_reference_id=new_case.reference_id,
                metadata={
                    "issue": new_case.issue.class_name,
                    "city": new_case.location.city if new_case.location else None,
                },
            )
        except Exception:
            pass
        return new_case if current_user.role == "admin" else _case_for_reporter(new_case)
    except (ValueError, UnsupportedIssueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except AuthorityProviderTimeout as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Authority source timed out.",
        ) from exc
    except AuthorityProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Authority information is temporarily unavailable.",
        ) from exc
    except ComplaintCaseDuplicateError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable. Complaint case persistence failed.",
        )


@router.get("/cases/my", response_model=ComplaintHistoryResponse, summary="Get authenticated citizen's complaint history")
async def get_my_complaint_cases(
    page: int = Query(1, ge=1, le=1000, description="Page number (1-indexed, max 1000)"),
    limit: int = Query(10, ge=1, le=50, description="Cases per page (max 50)"),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> ComplaintHistoryResponse:
    try:
        return await get_user_cases(current_user.user_id, page=page, limit=limit)
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.get(
    "/cases/map", response_model=MapCasesResponse,
    dependencies=[Depends(rate_limit_dependency(scope="citizen_map", limit=30, window_seconds=60))],
)
async def get_my_report_map(
    issue: str | None = Query(default=None, max_length=80),
    priority: str | None = Query(default=None, max_length=10),
    status_filter: str | None = Query(default=None, alias="status", max_length=40),
    created_from: str | None = Query(default=None, max_length=50),
    limit: int = Query(default=300, ge=1, le=500),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> MapCasesResponse:
    try:
        return await get_map_cases(
            actor_user_id=current_user.user_id, actor_role=current_user.role, own_reports=True,
            issue=issue, priority=priority, status=status_filter, created_from=created_from, limit=limit,
        )
    except ComplaintCaseDatabaseError as exc:
        raise HTTPException(503, "The report map is temporarily unavailable.") from exc


@router.get("/cases/{reference_id}", response_model=ComplaintCase, summary="Get an internal CVKI complaint case")
async def get_complaint_case(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> ComplaintCase:
    try:
        case = await get_case(reference_id)
        # Strict user isolation: only the owner can access their case
        if case.user_id != current_user.user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
        return case if current_user.role == "admin" else _case_for_reporter(case)
    except ComplaintCaseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.get("/cases/{reference_id}/status", response_model=ComplaintCaseStatus, summary="Get CVKI case status")
async def get_complaint_case_status(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> ComplaintCaseStatus:
    try:
        case = await get_case(reference_id)
        # Strict user isolation: only the owner can check status
        if case.user_id != current_user.user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
        return await get_case_status(reference_id)
    except ComplaintCaseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.get(
    "/cases/{reference_id}/submission-readiness",
    response_model=SubmissionReadinessResponse,
    summary="Evaluate case readiness for government dispatch packaging",
)
async def get_case_submission_readiness(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> SubmissionReadinessResponse:
    try:
        case = await get_case(reference_id)
        if case.user_id != current_user.user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
        return check_submission_readiness(case)
    except ComplaintCaseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.post(
    "/cases/{reference_id}/prepare-submission",
    response_model=PrepareSubmissionResponse,
    summary="Compile a verified government submission package without external submission",
)
async def prepare_case_submission(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> PrepareSubmissionResponse:
    try:
        case = await get_case(reference_id)
        if case.user_id != current_user.user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
        submission_case = case if current_user.role == "admin" else _case_for_reporter(case)
        _, response = await prepare_government_submission(submission_case, user_id=current_user.user_id)
        try:
            from app.services.audit import AuditService
            await AuditService.record_event(
                action="submission_prepared",
                result="success",
                actor_user_id=current_user.user_id,
                actor_role=current_user.role,
                resource_type="submission_package",
                resource_reference_id=reference_id,
            )
        except Exception:
            pass
        return response
    except ComplaintCaseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
    except (SubmissionBlockedError, SubmissionNotReadyError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.patch(
    "/cases/{reference_id}/status",
    response_model=CaseStatusUpdateResponse,
    summary="Update civic complaint case operational workflow status",
)
async def update_complaint_case_status(
    reference_id: str,
    payload: CaseStatusUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> CaseStatusUpdateResponse:
    try:
        return await transition_case_status(
            reference_id=reference_id,
            target_status=payload.status,
            actor_user_id=current_user.user_id,
            actor_role=current_user.role,
            reason=payload.reason,
            resolution_evidence=payload.resolution_evidence,
        )
    except ComplaintCaseNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CVKI case '{reference_id}' was not found.",
        )
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except ComplaintCaseDatabaseError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service is unavailable.",
        )


@router.get(
    "/cases/{reference_id}/provenance",
    response_model=CaseProvenanceResponse,
    summary="Get evidence provenance chain for a citizen's complaint case",
)
async def get_complaint_case_provenance(
    reference_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> CaseProvenanceResponse:
    try:
        case = await get_case(reference_id)
        if case.user_id != current_user.user_id and current_user.role != "admin":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
        provenance = provenance_engine.generate_case_provenance_chain(case)
        if current_user.role == "citizen":
            matched_ref = case.duplicate_analysis.matched_reference_id if case.duplicate_analysis else None
            if matched_ref:
                visible = [claim for claim in provenance.claims if matched_ref not in claim.model_dump_json()]
                visible_ids = {claim.evidence_id for claim in visible}
                provenance = provenance.model_copy(update={
                    "claims": visible,
                    "claim_groups": {
                        kind: [claim for claim in claims if claim.evidence_id in visible_ids]
                        for kind, claims in provenance.claim_groups.items()
                    },
                })
            for claim in provenance.claims:
                claim.metadata.pop("user_id", None)
                claim.metadata.pop("email", None)
                claim.metadata.pop("assigned_to_user_id", None)
        return provenance
    except ComplaintCaseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CVKI case was not found.")
