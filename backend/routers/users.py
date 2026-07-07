"""User router for DriveAssist."""
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from typing import List
import base64
from backend.auth.jwt_handler import get_current_user, require_user
from backend.schemas import UserUpdate, UserResponse, BookingCreate, BookingResponse, ReviewCreate, ReviewResponse
from backend.services import UserService, BookingService
from backend.database import db


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/profile", response_model=dict)
async def get_profile(current_user: dict = Depends(require_user)):
    """Get current user profile."""
    try:
        user = await UserService.get_profile(current_user["sub"])
        return {"success": True, "user": user}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/profile", response_model=dict)
async def update_profile(
    update_data: UserUpdate,
    current_user: dict = Depends(require_user)
):
    """Update user profile."""
    try:
        data = update_data.model_dump(exclude_unset=True)
        user = await UserService.update_profile(current_user["sub"], data)
        return {"success": True, "message": "Profile updated", "user": user}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/upload-photo", response_model=dict)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_user)
):
    """Upload profile photo."""
    contents = await file.read()
    encoded = base64.b64encode(contents).decode('utf-8')
    user = await UserService.update_profile(current_user["sub"], {
        "profile_photo": f"data:{file.content_type};base64,{encoded}"
    })
    return {"success": True, "message": "Photo uploaded", "user": user}


@router.get("/bookings", response_model=dict)
async def get_user_bookings(current_user: dict = Depends(require_user)):
    """Get user's booking history."""
    bookings = await UserService.get_bookings(current_user["sub"])
    return {"success": True, "bookings": bookings}


@router.post("/bookings", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking: BookingCreate,
    current_user: dict = Depends(require_user)
):
    """Create a new booking."""
    try:
        booking_data = booking.model_dump()
        booking_data["vehicle_type"] = booking_data["vehicle_type"].value
        result = await BookingService.create_booking(current_user["sub"], booking_data)

        if result.get("driver_id"):
            driver = await db.get_driver(result["driver_id"])
            if driver:
                result["driver"] = {
                    "id": driver["id"],
                    "name": driver["name"],
                    "phone": driver["phone"],
                    "vehicle_type": driver["vehicle_type"],
                    "vehicle_number": driver["vehicle_number"],
                    "rating": driver.get("rating", 0)
                }

        return {"success": True, "message": "Booking created", "booking": result}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/bookings/{booking_id}", response_model=dict)
async def get_booking(booking_id: str, current_user: dict = Depends(require_user)):
    """Get booking details."""
    booking = await db.get_booking(booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking["user_id"] != current_user["sub"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    if booking.get("driver_id"):
        driver = await db.get_driver(booking["driver_id"])
        if driver:
            booking["driver"] = driver

    return {"success": True, "booking": booking}


@router.post("/bookings/{booking_id}/cancel", response_model=dict)
async def cancel_booking(booking_id: str, current_user: dict = Depends(require_user)):
    """Cancel a booking."""
    try:
        result = await BookingService.cancel_booking(booking_id, current_user["sub"])
        return {"success": True, "message": "Booking cancelled", "booking": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/bookings/{booking_id}/review", response_model=dict, status_code=status.HTTP_201_CREATED)
async def submit_review(
    booking_id: str,
    review: ReviewCreate,
    current_user: dict = Depends(require_user)
):
    """Submit a review for completed ride."""
    booking = await db.get_booking(booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    if booking["user_id"] != current_user["sub"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    if booking["status"] not in ["ride_completed", "payment_completed"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot review this booking")

    existing = await db.get_booking_review(booking_id)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Review already submitted")

    review_data = review.model_dump()
    review_data["user_id"] = current_user["sub"]
    review_data["driver_id"] = booking["driver_id"]
    review_data["booking_id"] = booking_id
    review_data["created_at"] = "2024-01-01T00:00:00"

    result = await db.create_review(review_data)

    # Update driver rating
    reviews = await db.get_driver_reviews(booking["driver_id"])
    avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
    await db.update_driver(booking["driver_id"], {"rating": round(avg_rating, 1)})

    return {"success": True, "message": "Review submitted", "review": result}


@router.get("/notifications", response_model=dict)
async def get_notifications(current_user: dict = Depends(require_user)):
    """Get user notifications."""
    notifications = await db.get_user_notifications(current_user["sub"])
    return {"success": True, "notifications": notifications}
