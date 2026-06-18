from __future__ import annotations

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.schema import Plan, Subscription, Invoice, PaymentTransaction, User, SubscriptionStatus, PaymentStatus
from app.schemas.payment import PlanCreate, SubscriptionCreate, InvoiceCreate, PaymentOrderCreate, PaymentVerifyRequest, RazorpayWebhookRequest
from app.schemas.common import MessageResponse
from app.services.payment_service import PaymentService

router = APIRouter()

@router.post('/plans', status_code=201)
def create_plan(payload: PlanCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = Plan(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get('/plans')
def list_plans(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Plan).all()

@router.post('/subscriptions', status_code=201)
def create_subscription(payload: SubscriptionCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = Subscription(organization_id=payload.organization_id, plan_id=payload.plan_id, status=SubscriptionStatus.ACTIVE)
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get('/subscriptions/current/{organization_id}')
def get_current_subscription(organization_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = db.query(Subscription).filter(Subscription.organization_id == organization_id).order_by(Subscription.created_at.desc()).first()
    if not obj:
        raise HTTPException(status_code=404, detail='Subscription not found')
    return obj

@router.post('/invoices', status_code=201)
def create_invoice(payload: InvoiceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = db.query(Invoice).count() + 1
    obj = Invoice(organization_id=payload.organization_id, subscription_id=payload.subscription_id, amount_due=payload.amount_due, invoice_number=f'INV-{count:05d}')
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.post('/orders', status_code=201)
def create_payment_order(payload: PaymentOrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return PaymentService(db).create_payment_order(payload.organization_id, Decimal(payload.amount), payload.invoice_id)

@router.post('/verify')
def verify_payment(payload: PaymentVerifyRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return PaymentService(db).verify_payment(payload.transaction_id, payload.provider_payment_id, payload.status)

@router.post('/webhook', status_code=201)
def razorpay_webhook(payload: RazorpayWebhookRequest, db: Session = Depends(get_db)):
    return PaymentService(db).save_webhook(payload.event_name, payload.signature, payload.payload_json)
