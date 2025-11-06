"""
Authentication API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class Token(BaseModel):
    """Token response schema"""
    access_token: str
    token_type: str


class UserCreate(BaseModel):
    """User creation schema"""
    username: str
    email: str
    password: str
    full_name: str = ""


@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 compatible token login
    """
    # TODO: Implement actual authentication
    # - Verify credentials against database
    # - Generate JWT token
    # - Return token

    if form_data.username == "admin" and form_data.password == "admin":
        return {
            "access_token": "fake-token-for-development",
            "token_type": "bearer"
        }

    raise HTTPException(status_code=401, detail="Incorrect username or password")


@router.post("/register")
async def register(user: UserCreate):
    """
    Register a new user
    """
    # TODO: Implement user registration
    # - Hash password
    # - Create user in database
    # - Return user details

    return {
        "message": "User registered successfully",
        "username": user.username
    }


@router.get("/users/me")
async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Get current user information
    """
    # TODO: Implement user retrieval from token
    return {
        "id": "user-id",
        "username": "admin",
        "email": "admin@example.com",
        "role": "admin"
    }
