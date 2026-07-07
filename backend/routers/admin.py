"""Admin router for DriveAssist."""
from fastapi import APIRouter, HTTPException, status, Depends
from backend.auth.jwt_handler import require_admin
from backend.services import AdminService, AuthService
from backend.schemas import DashboardStats


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard", response_model=dict)
async def get_dashboard(current_user: dict = Depends(require_admin)):
    """Get admin dashboard statistics."""
    stats = await AdminService.get_dashboard()
    return {"success": True, "stats": stats}


@router.get("/users", response_model=dict)
async def get_all_users(current_user: dict = Depends(require_admin)):
    """Get all users."""
    users = await AdminService.get_all_users()
    return {"success": True, "users": users}


@router.get("/drivers", response_model=dict)
async def get_all_drivers(current_user: dict = Depends(require_admin)):
    """Get all drivers."""
    drivers = await AdminService.get_all_drivers()
    return {"success": True, "drivers": drivers}


@router.get("/bookings", response_model=dict)
async def get_all_bookings(current_user: dict = Depends(require_admin)):
    """Get all bookings."""
    bookings = await AdminService.get_all_bookings()
    return {"success": True, "bookings": bookings}


@router.post("/drivers", response_model=dict, status_code=status.HTTP_201_CREATED)
async def add_driver(
    driver_data: dict,
    current_user: dict = Depends(require_admin)
):
    """Add a new driver."""
    try:
        result = await AuthService.register_driver(driver_data)
        return {"success": True, "message": "Driver added", "driver": result["driver"]}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/drivers/{driver_id}/suspend", response_model=dict)
async def suspend_driver(driver_id: str, current_user: dict = Depends(require_admin)):
    """Suspend a driver."""
    try:
        driver = await AdminService.suspend_driver(driver_id)
        return {"success": True, "message": "Driver suspended", "driver": driver}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/drivers/{driver_id}/activate", response_model=dict)
async def activate_driver(driver_id: str, current_user: dict = Depends(require_admin)):
    """Activate a suspended driver."""
    try:
        driver = await AdminService.activate_driver(driver_id)
        return {"success": True, "message": "Driver activated", "driver": driver}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/drivers/{driver_id}", response_model=dict)
async def remove_driver(driver_id: str, current_user: dict = Depends(require_admin)):
    """Remove/delete a driver."""
    try:
        await AdminService.delete_driver(driver_id)
        return {"success": True, "message": "Driver removed"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/users/{user_id}", response_model=dict)
async def remove_user(user_id: str, current_user: dict = Depends(require_admin)):
    """Remove/delete a user."""
    try:
        await AdminService.delete_user(user_id)
        return {"success": True, "message": "User removed"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/report/bookings", response_model=dict)
async def get_booking_report(current_user: dict = Depends(require_admin)):
    """Generate booking report."""
    bookings = await AdminService.get_all_bookings()
    completed = [b for b in bookings if b["status"] == "payment_completed"]
    cancelled = [b for b in bookings if b["status"] == "cancelled"]
    pending = [b for b in bookings if b["status"] in ["pending", "driver_assigned"]]

    total_revenue = sum(b.get("total_amount", 0) for b in completed)

    report = {
        "total_bookings": len(bookings),
        "completed": len(completed),
        "cancelled": len(cancelled),
        "pending": len(pending),
        "total_revenue": total_revenue,
        "average_booking_value": total_revenue / len(completed) if completed else 0
    }

    return {"success": True, "report": report}


@router.get("/report/revenue", response_model=dict)
async def get_revenue_report(current_user: dict = Depends(require_admin)):
    """Generate revenue report."""
    bookings = await AdminService.get_all_bookings()
    completed = [b for b in bookings if b["status"] == "payment_completed"]

    total_revenue = sum(b.get("total_amount", 0) for b in completed)
    driver_payout = total_revenue * 0.8
    platform_commission = total_revenue * 0.2

    return {
        "success": True,
        "report": {
            "total_revenue": total_revenue,
            "driver_payouts": driver_payout,
            "platform_commission": platform_commission,
            "total_rides": len(completed)
        }
    }
