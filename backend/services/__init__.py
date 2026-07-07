"""Services layer for business logic."""
from datetime import datetime
from typing import Optional, List, Dict, Any
import random
import string
from backend.database import db
from backend.auth.jwt_handler import get_password_hash, verify_password, create_access_token
from backend.schemas import BookingStatus, DriverStatus, VehicleType


class AuthService:
    """Authentication service for all user types."""

    @staticmethod
    async def register_user(user_data: dict) -> dict:
        """Register a new user."""
        existing = await db.get_user_by_email(user_data["email"])
        if existing:
            raise ValueError("Email already registered")

        user_data["password"] = get_password_hash(user_data["password"])
        user_data["is_active"] = True
        user_data["created_at"] = datetime.utcnow().isoformat()

        user = await db.create_user(user_data)

        token = create_access_token({
            "sub": user["id"],
            "email": user["email"],
            "role": "user"
        })

        return {"user": user, "token": token}

    @staticmethod
    async def login_user(email: str, password: str) -> dict:
        """Login user."""
        user = await db.get_user_by_email(email)
        if not user:
            raise ValueError("Invalid email or password")

        if not verify_password(password, user["password"]):
            raise ValueError("Invalid email or password")

        if not user.get("is_active", True):
            raise ValueError("Account is deactivated")

        token = create_access_token({
            "sub": user["id"],
            "email": user["email"],
            "role": "user"
        })

        return {"user": user, "token": token}

    @staticmethod
    async def register_driver(driver_data: dict) -> dict:
        """Register a new driver."""
        existing = await db.get_driver_by_email(driver_data["email"])
        if existing:
            raise ValueError("Email already registered")

        driver_data["password"] = get_password_hash(driver_data["password"])
        driver_data["status"] = DriverStatus.OFFLINE.value
        driver_data["is_active"] = True
        driver_data["rating"] = 0.0
        driver_data["total_rides"] = 0
        driver_data["total_earnings"] = 0.0
        driver_data["created_at"] = datetime.utcnow().isoformat()

        driver = await db.create_driver(driver_data)

        token = create_access_token({
            "sub": driver["id"],
            "email": driver["email"],
            "role": "driver"
        })

        return {"driver": driver, "token": token}

    @staticmethod
    async def login_driver(email: str, password: str) -> dict:
        """Login driver."""
        driver = await db.get_driver_by_email(email)
        if not driver:
            raise ValueError("Invalid email or password")

        if not verify_password(password, driver["password"]):
            raise ValueError("Invalid email or password")

        if not driver.get("is_active", True):
            raise ValueError("Account is deactivated or suspended")

        token = create_access_token({
            "sub": driver["id"],
            "email": driver["email"],
            "role": "driver"
        })

        return {"driver": driver, "token": token}

    @staticmethod
    async def login_admin(email: str, password: str) -> dict:
        """Login admin."""
        admin = await db.get_admin_by_email(email)
        if not admin:
            raise ValueError("Invalid email or password")

        if not verify_password(password, admin["password"]):
            raise ValueError("Invalid email or password")

        token = create_access_token({
            "sub": admin["id"],
            "email": admin["email"],
            "role": "admin"
        })

        return {"admin": admin, "token": token}


class UserService:
    """User service for user-related operations."""

    @staticmethod
    async def get_profile(user_id: str) -> dict:
        """Get user profile."""
        user = await db.get_user(user_id)
        if not user:
            raise ValueError("User not found")
        # Remove password from response
        user.pop("password", None)
        return user

    @staticmethod
    async def update_profile(user_id: str, data: dict) -> dict:
        """Update user profile."""
        user = await db.update_user(user_id, data)
        user.pop("password", None)
        return user

    @staticmethod
    async def get_bookings(user_id: str) -> list:
        """Get user's booking history."""
        return await db.get_user_bookings(user_id)


class DriverService:
    """Driver service for driver-related operations."""

    @staticmethod
    async def get_profile(driver_id: str) -> dict:
        """Get driver profile."""
        driver = await db.get_driver(driver_id)
        if not driver:
            raise ValueError("Driver not found")
        driver.pop("password", None)
        return driver

    @staticmethod
    async def update_profile(driver_id: str, data: dict) -> dict:
        """Update driver profile."""
        driver = await db.update_driver(driver_id, data)
        driver.pop("password", None)
        return driver

    @staticmethod
    async def update_availability(driver_id: str, status: str) -> dict:
        """Update driver availability status."""
        if status not in [s.value for s in DriverStatus]:
            raise ValueError("Invalid status")
        driver = await db.update_driver(driver_id, {"status": status})
        driver.pop("password", None)
        return driver

    @staticmethod
    async def get_assigned_rides(driver_id: str) -> list:
        """Get rides assigned to driver."""
        bookings = await db.get_driver_assigned_bookings(driver_id)
        return bookings

    @staticmethod
    async def get_ride_history(driver_id: str) -> list:
        """Get driver's ride history."""
        return await db.get_driver_bookings(driver_id)

    @staticmethod
    async def get_earnings(driver_id: str) -> dict:
        """Calculate driver earnings."""
        bookings = await db.get_driver_bookings(driver_id)
        completed = [b for b in bookings if b["status"] == BookingStatus.PAYMENT_COMPLETED.value]
        total_earnings = sum(b.get("total_amount", 0) * 0.8 for b in completed)  # 80% to driver
        today_earnings = sum(
            b.get("total_amount", 0) * 0.8
            for b in completed
            if b.get("completed_at", "").startswith(datetime.utcnow().strftime("%Y-%m-%d"))
        )
        return {
            "total_earnings": total_earnings,
            "today_earnings": today_earnings,
            "total_rides": len(completed)
        }


class BookingService:
    """Booking service for ride booking operations."""

    @staticmethod
    def generate_otp() -> str:
        """Generate 4-digit OTP for ride verification."""
        return ''.join(random.choices(string.digits, k=4))

    @staticmethod
    async def find_nearest_driver(booking_data: dict) -> Optional[dict]:
        """Find the nearest available driver using smart algorithm."""
        vehicle_type = booking_data.get("vehicle_type")
        pickup = booking_data.get("pickup_location", "")

        # Get available drivers
        available_drivers = await db.get_available_drivers(
            vehicle_type=vehicle_type,
        )

        if not available_drivers:
            return None

        # Filter by service area if specified
        service_area = pickup.split(',')[-1].strip() if ',' in pickup else pickup[:20]
        area_drivers = [d for d in available_drivers if service_area.lower() in d.get("service_area", "").lower()]

        if area_drivers:
            # Prefer drivers with higher ratings
            sorted_drivers = sorted(area_drivers, key=lambda x: x.get("rating", 0), reverse=True)
            return sorted_drivers[0]

        # Fallback to any available driver
        sorted_drivers = sorted(available_drivers, key=lambda x: x.get("rating", 0), reverse=True)
        return sorted_drivers[0]

    @staticmethod
    async def create_booking(user_id: str, booking_data: dict) -> dict:
        """Create a new booking and assign driver."""
        booking_data["user_id"] = user_id
        booking_data["status"] = BookingStatus.PENDING.value
        booking_data["created_at"] = datetime.utcnow().isoformat()
        booking_data["otp"] = BookingService.generate_otp()

        # Try to find and assign a driver
        driver = await BookingService.find_nearest_driver(booking_data)

        if driver:
            booking_data["driver_id"] = driver["id"]
            booking_data["status"] = BookingStatus.DRIVER_ASSIGNED.value

            # Assign the ride
            await booking_data["driver_id"]

        booking = await db.create_booking(booking_data)

        if driver:
            # Update driver status to busy
            await db.update_driver(driver["id"], {"status": DriverStatus.BUSY.value})

            # Notify driver
            await db.create_notification({
                "driver_id": driver["id"],
                "title": "New Ride Assigned",
                "message": f"You have a new ride from {booking_data['pickup_location']}",
                "type": "ride_assigned",
                "created_at": datetime.utcnow().isoformat()
            })

        return booking

    @staticmethod
    async def cancel_booking(booking_id: str, user_id: str) -> dict:
        """Cancel a booking."""
        booking = await db.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking not found")

        if booking["user_id"] != user_id:
            raise ValueError("Unauthorized")

        if booking["status"] in [BookingStatus.RIDE_STARTED.value, BookingStatus.RIDE_COMPLETED.value,
                                 BookingStatus.PAYMENT_COMPLETED.value]:
            raise ValueError("Cannot cancel this booking")

        # Update booking status
        updated = await db.update_booking(booking_id, {"status": BookingStatus.CANCELLED.value})

        # Free up the driver
        if booking.get("driver_id"):
            await db.update_driver(booking["driver_id"], {"status": DriverStatus.AVAILABLE.value})

        return updated

    @staticmethod
    async def accept_ride(booking_id: str, driver_id: str) -> dict:
        """Driver accepts a ride."""
        booking = await db.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking not found")

        if booking["driver_id"] != driver_id:
            raise ValueError("Unauthorized")

        updated = await db.update_booking(booking_id, {"status": BookingStatus.ACCEPTED.value})

        # Notify user
        await db.create_notification({
            "user_id": booking["user_id"],
            "title": "Driver Accepted",
            "message": "Your driver has accepted the ride and is on the way!",
            "type": "ride_accepted",
            "created_at": datetime.utcnow().isoformat()
        })

        return updated

    @staticmethod
    async def reject_ride(booking_id: str, driver_id: str) -> dict:
        """Driver rejects a ride and assign to next driver."""
        booking = await db.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking not found")

        if booking["driver_id"] != driver_id:
            raise ValueError("Unauthorized")

        # Find next available driver
        new_driver = await BookingService.find_nearest_driver(booking)

        if new_driver:
            await db.update_booking(booking_id, {
                "driver_id": new_driver["id"],
                "status": BookingStatus.DRIVER_ASSIGNED.value
            })
            await db.update_driver(new_driver["id"], {"status": DriverStatus.BUSY.value})

            # Notify new driver
            await db.create_notification({
                "driver_id": new_driver["id"],
                "title": "New Ride Assigned",
                "message": f"You have a new ride from {booking['pickup_location']}",
                "type": "ride_assigned",
                "created_at": datetime.utcnow().isoformat()
            })
        else:
            # No drivers available - update status to pending
            await db.update_booking(booking_id, {"status": BookingStatus.PENDING.value, "driver_id": None})

            # Notify user
            await db.create_notification({
                "user_id": booking["user_id"],
                "title": "No Driver Available",
                "message": "No drivers are currently available. Please try again after a few minutes.",
                "type": "no_driver",
                "created_at": datetime.utcnow().isoformat()
            })

        # Free up the rejecting driver
        await db.update_driver(driver_id, {"status": DriverStatus.OFFLINE.value})

        return {"message": "Ride rejected", "reassigned": new_driver is not None}

    @staticmethod
    async def start_ride(booking_id: str, driver_id: str, otp: str) -> dict:
        """Start the ride after OTP verification."""
        booking = await db.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking not found")

        if booking["driver_id"] != driver_id:
            raise ValueError("Unauthorized")

        if booking.get("otp") != otp:
            raise ValueError("Invalid OTP")

        updated = await db.update_booking(booking_id, {
            "status": BookingStatus.RIDE_STARTED.value
        })

        # Notify user
        await db.create_notification({
            "user_id": booking["user_id"],
            "title": "Ride Started",
            "message": "Your ride has started!",
            "type": "ride_started",
            "created_at": datetime.utcnow().isoformat()
        })

        return updated

    @staticmethod
    async def complete_ride(booking_id: str, driver_id: str, distance: float = 0, amount: float = 0) -> dict:
        """Complete the ride."""
        booking = await db.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking not found")

        if booking["driver_id"] != driver_id:
            raise ValueError("Unauthorized")

        now = datetime.utcnow().isoformat()
        updated = await db.update_booking(booking_id, {
            "status": BookingStatus.RIDE_COMPLETED.value,
            "distance": distance,
            "total_amount": amount,
            "completed_at": now
        })

        # Update driver status and stats
        driver = await db.get_driver(driver_id)
        await db.update_driver(driver_id, {
            "status": DriverStatus.AVAILABLE.value,
            "total_rides": driver.get("total_rides", 0) + 1,
            "total_earnings": driver.get("total_earnings", 0) + amount * 0.8
        })

        # Notify user
        await db.create_notification({
            "user_id": booking["user_id"],
            "title": "Ride Completed",
            "message": "Your ride has been completed. Please make payment and rate your experience!",
            "type": "ride_completed",
            "created_at": now
        })

        return updated


class AdminService:
    """Admin service for admin operations."""

    @staticmethod
    async def get_dashboard() -> dict:
        """Get dashboard statistics."""
        return await db.get_stats()

    @staticmethod
    async def suspend_driver(driver_id: str) -> dict:
        """Suspend a driver."""
        driver = await db.update_driver(driver_id, {"is_active": False, "status": DriverStatus.OFFLINE.value})
        driver.pop("password", None)
        return driver

    @staticmethod
    async def activate_driver(driver_id: str) -> dict:
        """Activate a driver."""
        driver = await db.update_driver(driver_id, {"is_active": True, "status": DriverStatus.AVAILABLE.value})
        driver.pop("password", None)
        return driver

    @staticmethod
    async def delete_driver(driver_id: str) -> None:
        """Delete a driver."""
        await db.delete_driver(driver_id)

    @staticmethod
    async def delete_user(user_id: str) -> None:
        """Delete a user."""
        await db.delete_user(user_id)

    @staticmethod
    async def get_all_users() -> list:
        """Get all users."""
        users = await db.list_users()
        for user in users:
            user.pop("password", None)
        return users

    @staticmethod
    async def get_all_drivers() -> list:
        """Get all drivers."""
        drivers = await db.list_drivers()
        for driver in drivers:
            driver.pop("password", None)
        return drivers

    @staticmethod
    async def get_all_bookings() -> list:
        """Get all bookings."""
        return await db.get_all_bookings()
