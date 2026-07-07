"""Authentication router for DriveAssist."""
from fastapi import APIRouter, HTTPException, status
from backend.schemas import UserCreate, UserLogin, UserResponse, Token
from backend.schemas import DriverCreate, DriverLogin, DriverResponse
from backend.schemas import AdminLogin, AdminResponse
from backend.services import AuthService


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register_user(user: UserCreate):
    """Register a new user."""
    try:
        user_data = user.model_dump()
        result = await AuthService.register_user(user_data)
        return {
            "message": "Registration successful",
            "user": result["user"],
            "token": result["token"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/register-driver", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register_driver(driver: DriverCreate):
    """Register a new driver."""
    try:
        driver_data = driver.model_dump()
        driver_data["vehicle_type"] = driver_data["vehicle_type"].value
        result = await AuthService.register_driver(driver_data)
        return {
            "message": "Driver registration successful",
            "driver": result["driver"],
            "token": result["token"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=dict)
async def login_user(credentials: UserLogin):
    """Login as user."""
    try:
        result = await AuthService.login_user(credentials.email, credentials.password)
        return {
            "message": "Login successful",
            "user": result["user"],
            "token": result["token"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/login-driver", response_model=dict)
async def login_driver(credentials: DriverLogin):
    """Login as driver."""
    try:
        result = await AuthService.login_driver(credentials.email, credentials.password)
        return {
            "message": "Login successful",
            "driver": result["driver"],
            "token": result["token"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/login-admin", response_model=dict)
async def login_admin(credentials: AdminLogin):
    """Login as admin."""
    try:
        result = await AuthService.login_admin(credentials.email, credentials.password)
        return {
            "message": "Login successful",
            "admin": result["admin"],
            "token": result["token"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
