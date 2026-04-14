# routers/auth.py — handles user registration and JWT login.
# /auth/register accepts JSON; /auth/token accepts OAuth2 form fields.

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models import User
from app.schemas import Token, UserCreate, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


# Register a new user. Hashes the password before storing it.
# Returns 409 if the username is already taken.
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(body: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check whether the username already exists
    result = await db.execute(select(User).where(User.username == body.username))
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered",
        )

    # Create and persist the new user with a bcrypt-hashed password
    user = User(username=body.username, hashed_password=hash_password(body.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# Authenticate a user and return a signed JWT access token.
# Accepts standard OAuth2 form fields (username + password), not JSON.
@router.post("/token", response_model=Token)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    # Look up the user by username
    result = await db.execute(select(User).where(User.username == form.username))
    user = result.scalars().first()

    # Reject if user not found or password does not match
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Issue a JWT with the username as the subject claim
    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}
