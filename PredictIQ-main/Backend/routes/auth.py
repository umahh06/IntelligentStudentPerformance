from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.errors import DuplicateKeyError

from database.mongodb import get_users_collection
from schemas.auth import Token, UserPublic, UserRegister
from utils.security import (
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def register_user(payload: UserRegister) -> UserPublic:
    users_collection = get_users_collection()
    username = payload.username.strip().lower()
    email = payload.email.strip().lower()

    existing_user = await users_collection.find_one(
        {"$or": [{"username": username}, {"email": email}]}
    )
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists.")

    created_at = datetime.now(timezone.utc)
    user_document = {
        "username": username,
        "email": email,
        "hashed_password": get_password_hash(payload.password),
        "created_at": created_at,
    }

    try:
        result = await users_collection.insert_one(user_document)
    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Username or email already exists.")

    return UserPublic(
        id=str(result.inserted_id),
        username=username,
        email=email,
        created_at=created_at,
    )


@router.post("/login", response_model=Token)
async def login_user(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    users_collection = get_users_collection()

    user = await users_collection.find_one({"username": form_data.username.strip().lower()})
    if user is None:
        user = await users_collection.find_one({"email": form_data.username.strip().lower()})

    if user is None or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username/email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(user["_id"])})
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserPublic)
async def get_me(current_user: dict[str, Any] = Depends(get_current_user)) -> UserPublic:
    return UserPublic(
        id=str(current_user["_id"]),
        username=current_user["username"],
        email=current_user["email"],
        created_at=current_user["created_at"],
    )
