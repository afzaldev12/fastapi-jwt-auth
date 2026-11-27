"""FastAPI app: registration, login (JWT) and a protected route."""
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field

from database import create_user, get_user, init_db

# ---------------------------------------------------------------- Config

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret")  # signs every token; load from an env var in real apps
ALGORITHM = "HS256"                     # symmetric signing: same secret signs and verifies
ACCESS_TOKEN_EXPIRE_MINUTES = 60


# ------------------------------------------------------- App & security setup
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # runs once when the server starts
    yield


app = FastAPI(title="JWT Auth Demo (SQLite)", lifespan=lifespan)

# bcrypt hashes passwords with a random salt per password
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Reads the "Authorization: Bearer <token>" header; tokenUrl powers Swagger's Authorize button
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# ---------------------------------------------------------------- Models
class UserCreate(BaseModel):
    """Body for /register. Validation errors return automatically as HTTP 422."""
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None


class UserPublic(BaseModel):
    """What we expose about a user. Note: no password field."""
    username: str
    full_name: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ------------------------------------------------------- Security helpers
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    """Build a signed JWT. 'exp' is checked automatically when the token is decoded."""
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Return the user if credentials are valid, else None.
    Same None for 'no such user' and 'wrong password' so attackers can't tell which."""
    user = get_user(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return None
    return user


# --------------------------------------------- Dependency: who is calling?
async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserPublic:
    """Validate the bearer token and return the user. Add Depends(get_current_user)
    to any route to protect it."""
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Raises JWTError if the signature is wrong or the token has expired
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: Optional[str] = payload.get("sub")  # 'sub' = subject = whose token this is
        if username is None:
            raise credentials_exc
    except JWTError:
        raise credentials_exc

    user = get_user(username)  # make sure the user still exists
    if user is None:
        raise credentials_exc
    return UserPublic(username=user["username"], full_name=user["full_name"])


# ---------------------------------------------------------------- Routes
@app.post("/register", status_code=201, summary="Create a new user")
def register_user(body: UserCreate):
    hashed = hash_password(body.password)  # hash BEFORE storing
    create_user(body.username, hashed, body.full_name or "")
    return {"message": "User registered successfully"}


@app.post("/login", response_model=Token, summary="Log in and get a JWT")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # OAuth2PasswordRequestForm expects FORM data (not JSON): username + password
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user["username"]})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me", response_model=UserPublic, summary="Get my profile (protected)")
def read_me(current_user: UserPublic = Depends(get_current_user)):
    return current_user