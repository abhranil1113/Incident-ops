from __future__ import annotations

import json
from decimal import Decimal
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.schema import Invoice, PaymentTransaction, PaymentStatus, PaymentWebhookEvent

settings = get_settings()


class PaymentService:
    def __init__(self, db: Session):
        self.db = db

    def create_payment_order(self, organization_id: str, amount: Decimal, invoice_id: str | None = None) -> PaymentTransaction:
        tx = PaymentTransaction(
            organization_id=organization_id,
            invoice_id=invoice_id,
            amount=amount,
            currency='INR',
            status=PaymentStatus.CREATED,
            provider='razorpay',
            provider_order_id=f'order_{organization_id[:8]}_{int(amount * 100)}',
            payload_json=json.dumps({'base_url': settings.RAZORPAY_BASE_URL}),
        )
        self.db.add(tx)
        self.db.commit()
        self.db.refresh(tx)
        return tx

    def verify_payment(self, transaction_id: str, provider_payment_id: str, status: str) -> PaymentTransaction:
        tx = self.db.get(PaymentTransaction, transaction_id)
        if not tx:
            raise ValueError('Transaction not found')
        tx.provider_payment_id = provider_payment_id
        tx.status = PaymentStatus(status)
        self.db.commit()
        self.db.refresh(tx)
        return tx

    def save_webhook(self, event_name: str, signature: str | None, payload_json: str) -> PaymentWebhookEvent:
        event = PaymentWebhookEvent(event_name=event_name, signature=signature, payload_json=payload_json, processed=False)
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
