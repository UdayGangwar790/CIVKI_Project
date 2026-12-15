from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.deps import AuthenticatedUser, get_current_user
from app.core.config import settings
from app.core.csrf import create_csrf_token
from app.core.security import create_access_token
from app.core.rate_limit import rate_limit_dependency
from app.schemas.auth import (
    AuthResponse,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.user import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserInactiveError,
    UserNotFoundError,
    UserRepositoryUnavailableError,
    authenticate_user,
    change_user_password,
    get_user_by_id,
    register_user,
    update_user_profile,
)

router = APIRouter()


def _cookie_options() -> dict:
    """
    Common cookie configuration for production and local development.
    """
    return {
        "max_age": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "path": "/",
        "secure": settings.auth_cookie_secure,
        "samesite": settings.COOKIE_SAMESITE,
    }


def _set_auth_cookies(response: Response, token: str) -> None:
    """
    Establish the authenticated browser session.

    AUTH cookie:
      - HttpOnly so JavaScript cannot access the JWT.

    CSRF cookie:
      - Not HttpOnly because the frontend must read the token
        and send it in X-CSRF-Token.
    """

    cookie_options = _cookie_options()

    response.set_cookie(
        key=settings.AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        **cookie_options,
    )

    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=create_csrf_token(token),
        httponly=False,
        **cookie_options,
    )


def _clear_auth_cookies(response: Response) -> None:
    """
    Remove both authentication and CSRF cookies.
    """

    cookie_options = {
        "path": "/",
        "secure": settings.auth_cookie_secure,
        "samesite": settings.COOKIE_SAMESITE,
    }

    response.delete_cookie(
        key=settings.AUTH_COOKIE_NAME,
        httponly=True,
        **cookie_options,
    )

    response.delete_cookie(
        key=settings.CSRF_COOKIE_NAME,
        httponly=False,
        **cookie_options,
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new citizen account",
    dependencies=[
        Depends(
            rate_limit_dependency(
                scope="registration",
                limit=settings.REGISTRATION_RATE_LIMIT_REQUESTS,
                window_seconds=settings.REGISTRATION_RATE_LIMIT_WINDOW_SECONDS,
            )
        )
    ],
)
async def register(
    request: UserRegisterRequest,
    response: Response,
) -> AuthResponse:

    try:
        user = await register_user(request)

        role = user.get("role", "citizen")

        token = create_access_token(
            user_id=user["user_id"],
            email=user["email"],
            role=role,
            session_version=user.get("session_version", 0),
        )

        _set_auth_cookies(response, token)

        return AuthResponse(user=UserResponse.model_validate(user))

    except UserAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    except UserRepositoryUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Account service is temporarily unavailable.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Authenticate a user and establish a session cookie",
    dependencies=[
        Depends(
            rate_limit_dependency(
                scope="login",
                limit=settings.LOGIN_RATE_LIMIT_REQUESTS,
                window_seconds=settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS,
            )
        )
    ],
)
async def login(
    request: UserLoginRequest,
    response: Response,
) -> AuthResponse:

    try:
        user = await authenticate_user(request)

        role = user.get("role", "citizen")

        token = create_access_token(
            user_id=user["user_id"],
            email=user["email"],
            role=role,
            session_version=user.get("session_version", 0),
        )

        # Audit login event.
        try:
            from app.services.audit import AuditService

            await AuditService.record_event(
                action="auth_login",
                result="success",
                actor_user_id=user["user_id"],
                actor_role=role,
                resource_type="auth",
                metadata={
                    "email": user["email"],
                },
            )
        except Exception:
            # Audit failure must not prevent successful authentication.
            pass

        _set_auth_cookies(response, token)

        return AuthResponse(user=UserResponse.model_validate(user))

    except InvalidCredentialsError:

        try:
            from app.services.audit import AuditService

            await AuditService.record_event(
                action="auth_login",
                result="failure",
                actor_user_id=None,
                actor_role=None,
                resource_type="auth",
                metadata={
                    "attempted_email": request.email,
                },
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    except UserInactiveError:

        try:
            from app.services.audit import AuditService

            await AuditService.record_event(
                action="auth_login",
                result="failure",
                actor_user_id=None,
                actor_role=None,
                resource_type="auth",
                metadata={
                    "attempted_email": request.email,
                    "reason": "inactive_account",
                },
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    except UserRepositoryUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Account service is temporarily unavailable.",
        )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Clear the current session",
)
async def logout(response: Response) -> Response:

    _clear_auth_cookies(response)

    response.status_code = status.HTTP_204_NO_CONTENT

    return response


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user profile",
)
async def get_me(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> UserResponse:

    try:
        user = await get_user_by_id(current_user.user_id)
    except UserRepositoryUnavailableError as exc:
        raise HTTPException(503, "Account service is temporarily unavailable.") from exc
    if user is None or not user.get("is_active", True):
        raise HTTPException(401, "Account is unavailable.")
    return UserResponse.model_validate(user)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    fields: ProfileUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> UserResponse:
    try:
        user = await update_user_profile(current_user.user_id, fields)
    except UserNotFoundError as exc:
        raise HTTPException(401, "Account is unavailable.") from exc
    except UserRepositoryUnavailableError as exc:
        raise HTTPException(503, "Account service is temporarily unavailable.") from exc
    return UserResponse.model_validate(user)


@router.post(
    "/me/password",
    status_code=204,
    dependencies=[Depends(rate_limit_dependency(scope="password_change", limit=5, window_seconds=60))],
)
async def update_password(
    request: PasswordChangeRequest,
    response: Response,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> Response:
    try:
        await change_user_password(current_user.user_id, request.current_password, request.new_password)
    except InvalidCredentialsError as exc:
        raise HTTPException(400, str(exc)) from exc
    except UserRepositoryUnavailableError as exc:
        raise HTTPException(503, "Account service is temporarily unavailable.") from exc
    _clear_auth_cookies(response)
    response.status_code = 204
    return response
