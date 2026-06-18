from __future__ import annotations

from app.core.config import get_settings

settings = get_settings()


class RazorpayClient:
    def __init__(self) -> None:
        self.base_url = settings.RAZORPAY_BASE_URL
        self.key_id = settings.RAZORPAY_KEY_ID
        self.key_secret = settings.RAZORPAY_KEY_SECRET

    def create_order_payload(self, amount: str, currency: str = 'INR') -> dict:
        return {'amount': amount, 'currency': currency, 'notes': {'source': 'IncidentOps'}}
