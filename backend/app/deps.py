from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from app.audit import write_audit_event
from app.config import settings
from app.db import AppSession
from app.permissions import has_permission
from app.security import ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if not payload.get("tenant_id") or not payload.get("role"):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {
        "user_id": payload.get("sub"),
        "username": payload.get("username"),
        "tenant_id": payload.get("tenant_id"),
        "role": payload.get("role"),
    }


def require_permission(permission: str):
    def permission_dependency(
        request: Request, current_user: dict = Depends(get_current_user)
    ):
        if not has_permission(current_user["role"], permission):
            with AppSession() as session:
                write_audit_event(
                    session,
                    action="ACCESS",
                    outcome="DENIED",
                    username=current_user["username"],
                    user_id=current_user["user_id"],
                    tenant_id=current_user["tenant_id"],
                    detail="missing permission: " + permission,
                    ip_address=request.client.host if request.client else None,
                )
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this resource",
            )
        return current_user

    return permission_dependency
