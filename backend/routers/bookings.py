"""Public booking router for DriveAssist."""
from fastapi import APIRouter, HTTPException, status
from backend.schemas import ContactForm
from backend.database import db


router = APIRouter(prefix="/public", tags=["Public"])


@router.post("/contact", response_model=dict)
async def submit_contact_form(contact: ContactForm):
    """Submit contact form."""
    return {
        "success": True,
        "message": "Thank you for contacting us. We will get back to you soon!"
    }


@router.get("/available-drivers", response_model=dict)
async def check_driver_availability():
    """Check if drivers are available in the area."""
    drivers = await db.get_available_drivers()
    return {
        "success": True,
        "available": len(drivers) > 0,
        "count": len(drivers)
    }
