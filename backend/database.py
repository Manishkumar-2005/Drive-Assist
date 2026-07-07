"""Database connection and operations for Supabase."""
import httpx
from typing import Optional, List, Dict, Any
from backend.config import settings


class SupabaseDB:
    """Supabase database operations handler."""

    def __init__(self):
        self.base_url = settings.SUPABASE_URL
        self.api_key = settings.SUPABASE_KEY
        self.headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }

    async def _request(self, method: str, table: str, data: Optional[Dict] = None,
                       filters: Optional[Dict] = None, select: str = "*",
                       order: Optional[str] = None, limit: Optional[int] = None,
                       single: bool = False) -> Any:
        """Make HTTP request to Supabase REST API."""
        url = f"{self.base_url}/rest/v1/{table}?select={select}"

        if filters:
            for key, value in filters.items():
                if isinstance(value, dict):
                    for op, val in value.items():
                        url += f"&{key}={op}.{val}"
                else:
                    url += f"&{key}=eq.{value}"

        if order:
            url += f"&order={order}"

        if limit:
            url += f"&limit={limit}"

        if single:
            url += "&limit=1"

        async with httpx.AsyncClient() as client:
            if method == "GET":
                response = await client.get(url, headers=self.headers)
            elif method == "POST":
                response = await client.post(url, headers=self.headers, json=data)
            elif method == "PATCH":
                if filters:
                    for key, value in filters.items():
                        if not isinstance(value, dict):
                            url += f"&{key}=eq.{value}"
                response = await client.patch(url, headers=self.headers, json=data)
            elif method == "DELETE":
                if filters:
                    for key, value in filters.items():
                        if not isinstance(value, dict):
                            url += f"&{key}=eq.{value}"
                response = await client.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Unsupported method: {method}")

            if response.status_code == 204:
                return None

            result = response.json()

            if single and isinstance(result, list):
                return result[0] if result else None

            return result

    # User operations
    async def create_user(self, user_data: Dict) -> Dict:
        """Create a new user."""
        return await self._request("POST", "users", data=user_data)

    async def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user by ID."""
        return await self._request("GET", "users", filters={"id": user_id}, single=True)

    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email."""
        return await self._request("GET", "users", filters={"email": email}, single=True)

    async def update_user(self, user_id: str, data: Dict) -> Dict:
        """Update user."""
        return await self._request("PATCH", "users", data=data, filters={"id": user_id})

    async def delete_user(self, user_id: str) -> None:
        """Delete user."""
        await self._request("DELETE", "users", filters={"id": user_id})

    async def list_users(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """List all users."""
        return await self._request("GET", "users", limit=limit)

    # Driver operations
    async def create_driver(self, driver_data: Dict) -> Dict:
        """Create a new driver."""
        return await self._request("POST", "drivers", data=driver_data)

    async def get_driver(self, driver_id: str) -> Optional[Dict]:
        """Get driver by ID."""
        return await self._request("GET", "drivers", filters={"id": driver_id}, single=True)

    async def get_driver_by_email(self, email: str) -> Optional[Dict]:
        """Get driver by email."""
        return await self._request("GET", "drivers", filters={"email": email}, single=True)

    async def update_driver(self, driver_id: str, data: Dict) -> Dict:
        """Update driver."""
        return await self._request("PATCH", "drivers", data=data, filters={"id": driver_id})

    async def delete_driver(self, driver_id: str) -> None:
        """Delete driver."""
        await self._request("DELETE", "drivers", filters={"id": driver_id})

    async def list_drivers(self, limit: int = 50) -> List[Dict]:
        """List all drivers."""
        return await self._request("GET", "drivers", limit=limit)

    async def get_available_drivers(self, vehicle_type: Optional[str] = None,
                                     service_area: Optional[str] = None) -> List[Dict]:
        """Get available drivers filtered by criteria."""
        filters = {"status": "available", "is_active": True}
        if vehicle_type:
            filters["vehicle_type"] = vehicle_type
        if service_area:
            filters["service_area"] = service_area
        return await self._request("GET", "drivers", filters=filters)

    # Admin operations
    async def create_admin(self, admin_data: Dict) -> Dict:
        """Create a new admin."""
        return await self._request("POST", "admins", data=admin_data)

    async def get_admin(self, admin_id: str) -> Optional[Dict]:
        """Get admin by ID."""
        return await self._request("GET", "admins", filters={"id": admin_id}, single=True)

    async def get_admin_by_email(self, email: str) -> Optional[Dict]:
        """Get admin by email."""
        return await self._request("GET", "admins", filters={"email": email}, single=True)

    # Booking operations
    async def create_booking(self, booking_data: Dict) -> Dict:
        """Create a new booking."""
        return await self._request("POST", "bookings", data=booking_data)

    async def get_booking(self, booking_id: str) -> Optional[Dict]:
        """Get booking by ID."""
        return await self._request("GET", "bookings", filters={"id": booking_id}, single=True)

    async def update_booking(self, booking_id: str, data: Dict) -> Dict:
        """Update booking."""
        return await self._request("PATCH", "bookings", data=data, filters={"id": booking_id})

    async def get_user_bookings(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get bookings for a user."""
        return await self._request("GET", "bookings", filters={"user_id": user_id},
                                   order="created_at.desc", limit=limit)

    async def get_driver_bookings(self, driver_id: str, limit: int = 50) -> List[Dict]:
        """Get bookings for a driver."""
        return await self._request("GET", "bookings", filters={"driver_id": driver_id},
                                   order="created_at.desc", limit=limit)

    async def get_all_bookings(self, limit: int = 100) -> List[Dict]:
        """Get all bookings."""
        return await self._request("GET", "bookings", order="created_at.desc", limit=limit)

    async def get_pending_bookings(self) -> List[Dict]:
        """Get all pending bookings."""
        return await self._request("GET", "bookings", filters={"status": "pending"})

    async def get_driver_assigned_bookings(self, driver_id: str) -> List[Dict]:
        """Get bookings assigned to a driver but not yet accepted/completed."""
        return await self._request("GET", "bookings",
                                   filters={"driver_id": driver_id, "status": "driver_assigned"})

    # Review operations
    async def create_review(self, review_data: Dict) -> Dict:
        """Create a new review."""
        return await self._request("POST", "reviews", data=review_data)

    async def get_booking_review(self, booking_id: str) -> Optional[Dict]:
        """Get review for a booking."""
        return await self._request("GET", "reviews", filters={"booking_id": booking_id}, single=True)

    async def get_driver_reviews(self, driver_id: str) -> List[Dict]:
        """Get reviews for a driver."""
        return await self._request("GET", "reviews", filters={"driver_id": driver_id})

    # Notification operations
    async def create_notification(self, notification_data: Dict) -> Dict:
        """Create a new notification."""
        return await self._request("POST", "notifications", data=notification_data)

    async def get_user_notifications(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get notifications for a user."""
        return await self._request("GET", "notifications", filters={"user_id": user_id},
                                   order="created_at.desc", limit=limit)

    async def get_driver_notifications(self, driver_id: str, limit: int = 50) -> List[Dict]:
        """Get notifications for a driver."""
        return await self._request("GET", "notifications", filters={"driver_id": driver_id},
                                   order="created_at.desc", limit=limit)

    async def mark_notification_read(self, notification_id: str) -> Dict:
        """Mark notification as read."""
        return await self._request("PATCH", "notifications", data={"is_read": True},
                                   filters={"id": notification_id})

    # Payment operations
    async def create_payment(self, payment_data: Dict) -> Dict:
        """Create a new payment."""
        return await self._request("POST", "payments", data=payment_data)

    async def get_payment(self, payment_id: str) -> Optional[Dict]:
        """Get payment by ID."""
        return await self._request("GET", "payments", filters={"id": payment_id}, single=True)

    async def get_booking_payment(self, booking_id: str) -> Optional[Dict]:
        """Get payment for a booking."""
        return await self._request("GET", "payments", filters={"booking_id": booking_id}, single=True)

    # Analytics
    async def get_stats(self) -> Dict:
        """Get dashboard statistics."""
        users = await self._request("GET", "users", select="id")
        drivers = await self._request("GET", "drivers", select="id,status")
        bookings = await self._request("GET", "bookings", select="id,status,total_amount")
        payments = await self._request("GET", "payments", select="amount,status")

        active_drivers = len([d for d in drivers if d.get("status") == "available"])
        busy_drivers = len([d for d in drivers if d.get("status") == "busy"])
        total_revenue = sum(p.get("amount", 0) for p in payments if p.get("status") == "completed")

        return {
            "total_users": len(users),
            "total_drivers": len(drivers),
            "active_drivers": active_drivers,
            "busy_drivers": busy_drivers,
            "total_bookings": len(bookings),
            "total_revenue": total_revenue
        }


# Global database instance
db = SupabaseDB()
