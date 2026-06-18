from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel, Field


class PlanCreate(BaseModel):
    organization_id: str | None = None
    code: str
    name: str
    amount: Decimal
    currency: str = 'INR'
    interval: str = 'monthly'


class SubscriptionCreate(BaseModel):
    organization_id: str
    plan_id: str


class InvoiceCreate(BaseModel):
    organization_id: str
    subscription_id: str | None = None
    amount_due: Decimal
    due_at: str | None = None


class PaymentOrderCreate(BaseModel):
    organization_id: str
    invoice_id: str | None = None
    amount: Decimal
    currency: str = 'INR'


class PaymentVerifyRequest(BaseModel):
    transaction_id: str
    provider_payment_id: str
    status: str = Field(pattern='^(paid|failed|refunded|pending)$')


class RazorpayWebhookRequest(BaseModel):
    event_name: str
    signature: str | None = None
    payload_json: str
