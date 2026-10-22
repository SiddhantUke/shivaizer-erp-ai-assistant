from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text

from app.audit import write_audit_event
from app.deps import get_current_user
from app.db import AppSession
from app.permissions import permissions_for
from app.security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends()):
    client_ip = request.client.host if request.client else None
    with AppSession() as session:
        row = session.execute(
            text(
                "SELECT user_id, username, password_hash, role_name, tenant_id, is_active "
                "FROM app_users WHERE username = :username"
            ),
            {"username": form.username},
        ).mappings().first()

        if (
            row is None
            or not row["is_active"]
            or not verify_password(form.password, row["password_hash"])
        ):
            write_audit_event(
                session,
                action="LOGIN",
                outcome="DENIED",
                username=form.username,
                detail="invalid credentials",
                ip_address=client_ip,
            )
            raise HTTPException(
                status_code=401, detail="Invalid username or password"
            )

        user_id = str(row["user_id"])
        token = create_access_token(
            user_id, row["username"], row["tenant_id"], row["role_name"]
        )
        write_audit_event(
            session,
            action="LOGIN",
            outcome="SUCCESS",
            username=row["username"],
            user_id=row["user_id"],
            tenant_id=row["tenant_id"],
            detail="role=" + row["role_name"],
            ip_address=client_ip,
        )
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": row["username"],
        "role": row["role_name"],
        "tenant_id": row["tenant_id"],
    }


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return current_user


@router.get("/permissions")
def my_permissions(current_user: dict = Depends(get_current_user)):
    return {
        "role": current_user["role"],
        "permissions": sorted(permissions_for(current_user["role"])),
    }
