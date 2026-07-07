"""Pydantic schemas for DriveAssist API."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator
from enum import Enum


# Enums
class UserRole(str, Enum):
    USER = "user"
    DRIVER = "driver"
    ADMIN = "admin"


class BookingStatus(str, Enum):
    PENDING = "pending"
    DRIVER_ASSIGNED = "driver_assigned"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    DRIVER_ARRIVING = "driver_arriving"
    RIDE_STARTED = "ride_started"
    RIDE_COMPLETED = "ride_completed"
    PAYMENT_COMPLETED = "payment_completed"
    CANCELLED = "cancelled"


class DriverStatus(str, Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class VehicleType(str, Enum):
    SEDAN = "sedan"
    SUV = "suv"
    HATCHBACK = "hatchback"
    LUXURY = "luxury"
    VAN = "van"


# Base models
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None


# User schemas
class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=15)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

    @validator('phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('Phone must contain only digits')
        return v


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None, min_length=10, max_length=15)
    address: Optional[str] = None
    profile_photo: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: str
    address: Optional[str] = None
    profile_photo: Optional[str] = None
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True


class UserWithBookings(UserResponse):
    bookings: List['BookingResponse'] = []


# Driver schemas
class DriverBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=15)


class DriverCreate(DriverBase):
    password: str = Field(..., min_length=6)
    license_number: str = Field(..., min_length=5)
    vehicle_type: VehicleType
    vehicle_number: str = Field(..., min_length=3)
    service_area: str = Field(..., min_length=2)

    @validator('phone')
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError('Phone must contain only digits')
        return v


class DriverUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    license_number: Optional[str] = None
    vehicle_type: Optional[VehicleType] = None
    vehicle_number: Optional[str] = None
    service_area: Optional[str] = None
    profile_photo: Optional[str] = None
    license_photo: Optional[str] = None


class DriverLogin(BaseModel):
    email: EmailStr
    password: str


class DriverResponse(DriverBase):
    id: str
    license_number: str
    vehicle_type: str
    vehicle_number: str
    service_area: str
    address: Optional[str] = None
    profile_photo: Optional[str] = None
    license_photo: Optional[str] = None
    status: DriverStatus = DriverStatus.OFFLINE
    is_active: bool = True
    rating: float = 0.0
    total_rides: int = 0
    total_earnings: float = 0.0
    created_at: datetime

    class Config:
        from_attributes = True


# Admin schemas
class AdminBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr


class AdminCreate(AdminBase):
    password: str = Field(..., min_length=6)


class AdminLogin(BaseModel):
    email: EmailStr
    password: str


class AdminResponse(AdminBase):
    id: str
    is_superuser: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


# Booking schemas
class BookingBase(BaseModel):
    pickup_location: str = Field(..., min_length=5)
    drop_location: str = Field(..., min_length=5)
    booking_date: str
    booking_time: str
    booking_purpose: str = Field(..., min_length=3)
    vehicle_type: VehicleType
    additional_notes: Optional[str] = None


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    status: Optional[BookingStatus] = None
    driver_id: Optional[str] = None
    otp: Optional[str] = None
    total_amount: Optional[float] = None


class BookingResponse(BookingBase):
    id: str
    user_id: str
    driver_id: Optional[str] = None
    status: BookingStatus
    otp: Optional[str] = None
    total_amount: Optional[float] = None
    distance: Optional[float] = None
    duration: Optional[int] = None
    pickup_lat: Optional[float] = None
    pickup_lng: Optional[float] = None
    drop_lat: Optional[float] = None
    drop_lng: Optional[float] = None
    driver: Optional[DriverResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Review schemas
class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=500)


class ReviewCreate(ReviewBase):
    booking_id: str


class ReviewResponse(ReviewBase):
    id: str
    booking_id: str
    user_id: str
    driver_id: str
    created_at: datetime

    class Config:
        from_attributes = True


# Payment schemas
class PaymentBase(BaseModel):
    amount: float = Field(..., gt=0)
    payment_method: str = Field(..., min_length=3)


class PaymentCreate(PaymentBase):
    booking_id: str


class PaymentResponse(PaymentBase):
    id: str
    booking_id: str
    status: PaymentStatus
    transaction_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Notification schemas
class NotificationBase(BaseModel):
    title: str
    message: str
    type: str


class NotificationCreate(NotificationBase):
    user_id: Optional[str] = None
    driver_id: Optional[str] = None


class NotificationResponse(NotificationBase):
    id: str
    user_id: Optional[str] = None
    driver_id: Optional[str] = None
    is_read: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard stats
class DashboardStats(BaseModel):
    total_users: int
    total_drivers: int
    active_drivers: int
    busy_drivers: int
    total_bookings: int
    total_revenue: float


# Contact form
class ContactForm(BaseModel):
    name: str = Field(..., min_length=2)
    email: EmailStr
    subject: str = Field(..., min_length=3)
    message: str = Field(..., min_length=10)


# Update the forward references
UserWithBookings.model_rebuild()
