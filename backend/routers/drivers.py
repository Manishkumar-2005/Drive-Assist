"""Driver router for DriveAssist."""
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from backend.auth.jwt_handler import require_driver
from backend.schemas import DriverUpdate, DriverStatus
from backend.services import DriverService, BookingService
from backend.database import db
import base64


router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.get("/profile", response_model=dict)
async def get_profile(current_user: dict = Depends(require_driver)):
    """Get driver profile."""
    try:
        driver = await DriverService.get_profile(current_user["sub"])
        return {"success": True, "driver": driver}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/profile", response_model=dict)
async def update_profile(
    update_data: DriverUpdate,
    current_user: dict = Depends(require_driver)
):
    """Update driver profile."""
    try:
        data = update_data.model_dump(exclude_unset=True)
        if "vehicle_type" in data and data["vehicle_type"]:
            data["vehicle_type"] = data["vehicle_type"].value
        driver = await DriverService.update_profile(current_user["sub"], data)
        return {"success": True, "message": "Profile updated", "driver": driver}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/upload-photo", response_model=dict)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_driver)
):
    """Upload profile photo."""
    contents = await file.read()
    encoded = base64.b64encode(contents).decode('utf-8')
    driver = await DriverService.update_profile(current_user["sub"], {
        "profile_photo": f"data:{file.content_type};base64,{encoded}"
    })
    return {"success": True, "message": "Photo uploaded", "driver": driver}


@router.post("/upload-license", response_model=dict)
async def upload_license_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_driver)
):
    """Upload license photo."""
    contents = await file.read()
    encoded = base64.b64encode(contents).decode('utf-8')
    driver = await DriverService.update_profile(current_user["sub"], {
        "license_photo": f"data:{file.content_type};base64,{encoded}"
    })
    return {"success": True, "message": "License uploaded", "driver": driver}


@router.post("/availability", response_model=dict)
async def update_availability(
    status_value: str,
    current_user: dict = Depends(require_driver)
):
    """Update driver availability (available/busy/offline)."""
    try:
        driver = await DriverService.update_availability(current_user["sub"], status_value)
        return {"success": True, "message": f"Status updated to {status_value}", "driver": driver}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/assigned-rides", response_model=dict)
async def get_assigned_rides(current_user: dict = Depends(require_driver)):
    """Get rides assigned to driver."""
    rides = await DriverService.get_assigned_rides(current_user["sub"])
    return {"success": True, "rides": rides}


@router.get("/ride-history", response_model=dict)
async def get_ride_history(current_user: dict = Depends(require_driver)):
    """Get driver's ride history."""
    history = await DriverService.get_ride_history(current_user["sub"])
    return {"success": True, "rides": history}


@router.get("/earnings", response_model=dict)
async def get_earnings(current_user: dict = Depends(require_driver)):
    """Get driver earnings."""
    earnings = await DriverService.get_earnings(current_user["sub"])
    return {"success": True, **earnings}


@router.get("/notifications", response_model=dict)
async def get_notifications(current_user: dict = Depends(require_driver)):
    """Get driver notifications."""
    notifications = await db.get_driver_notifications(current_user["sub"])
    return {"success": True, "notifications": notifications}


@router.post("/rides/{booking_id}/accept", response_model=dict)
async def accept_ride(booking_id: str, current_user: dict = Depends(require_driver)):
    """Accept an assigned ride."""
    try:
        result = await BookingService.accept_ride(booking_id, current_user["sub"])
        return {"success": True, "message": "Ride accepted", "booking": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/rides/{booking_id}/reject", response_model=dict)
async def reject_ride(booking_id: str, current_user: dict = Depends(require_driver)):
    """Reject an assigned ride."""
    try:
        result = await BookingService.reject_ride(booking_id, current_user["sub"])
        return {"success": True, "message": "Ride rejected", **result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/rides/{booking_id}/arriving", response_model=dict)
async def driver_arriving(booking_id: str, current_user: dict = Depends(require_driver)):
    """Mark driver as arriving at pickup."""
    booking = await db.get_booking(booking_id)
    if not booking or booking["driver_id"] != current_user["sub"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    result = await db.update_booking(booking_id, {"status": "driver_arriving"})

    await db.create_notification({
        "user_id": booking["user_id"],
        "title": "Driver Arriving",
        "message": "Your driver is arriving at your pickup location!",
        "type": "driver_arriving"
    })

    return {"success": True, "message": "Status updated", "booking": result}


@router.post("/rides/{booking_id}/start", response_model=dict)
async def start_ride(
    booking_id: str,
    otp: str,
    current_user: dict = Depends(require_driver)
):
    """Start the ride after OTP verification."""
    try:
        result = await BookingService.start_ride(booking_id, current_user["sub"], otp)
        return {"success": True, "message": "Ride started", "booking": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/rides/{booking_id}/complete", response_model=dict)
async def complete_ride(
    booking_id: str,
    distance: float = 0,
    amount: float = 0,
    current_user: dict = Depends(require_driver)
):
    """Complete the ride."""
    try:
        result = await BookingService.complete_ride(booking_id, current_user["sub"], distance, amount)
        return {"success": True, "message": "Ride completed", "booking": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/reviews", response_model=dict)
async def get_reviews(current_user: dict = Depends(require_driver)):
    """Get driver reviews."""
    reviews = await db.get_driver_reviews(current_user["sub"])
    return {"success": True, "reviews": reviews}
