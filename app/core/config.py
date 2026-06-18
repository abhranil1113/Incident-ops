from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    SMTP_USERNAME: str = ''
    SMTP_PASSWORD: str = ''
    SMTP_HOST: str = ''
    SMTP_PORT: int = 587
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    MAIL_FROM_EMAIL: str = 'noreply@example.com'
    JWT_ALGORITHM: str = 'HS256'
    RAZORPAY_BASE_URL: str = 'https://api.razorpay.com/v1'
    RAZORPAY_KEY_ID: str = ''
    RAZORPAY_KEY_SECRET: str = ''
    DATABASE_URL: str = 'postgresql+psycopg2://incidentops:incidentops@localhost:5432/incidentops'
    OTP_HASH_SECRET: str = 'otp-secret'
    SESSION_HASH_SECRET: str = 'session-secret'
    PASSENGER_QR_SECRET: str = 'qr-secret'
    PASSENGER_PAYMENT_HOLD_MINUTES: int = 15
    PAYMENT_RECONCILE_INTERVAL_SECONDS: int = 120
    PAYMENT_RECONCILE_BATCH_SIZE: int = 100
    PAYMENT_RECONCILE_LOCK_KEY: str = 'payment-reconcile-lock'
    CANCELLED_BOOKING_REFUND_BATCH_SIZE: int = 100
    CANCELLED_BOOKING_REFUND_INTERVAL_SECONDS: int = 180
    CANCELLED_BOOKING_REFUND_LOCK_KEY: str = 'cancelled-booking-refund-lock'
    UNSTARTED_TRIP_CANCEL_BATCH_SIZE: int = 100
    UNSTARTED_TRIP_CANCEL_INTERVAL_SECONDS: int = 180
    UNSTARTED_TRIP_CANCEL_LOCK_KEY: str = 'unstarted-trip-cancel-lock'
    TRIP_START_GRACE_MINUTES: int = 10
    DRIVER_TRIP_REMINDER_INTERVAL_SECONDS: int = 600
    DRIVER_TRIP_REMINDER_LOCK_KEY: str = 'driver-trip-reminder-lock'
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE_SECONDS: int = 1800
    DB_POOL_PRE_PING: bool = True
    DB_POOL_USE_LIFO: bool = True
    ENABLE_DEV_NOTIFICATION_TRIGGER: bool = True
    VEHICLE_REGISTRATION_REMINDER_LOCK_KEY: str = 'vehicle-registration-reminder-lock'
    VEHICLE_REGISTRATION_REMINDER_WARNING_DAYS: int = 30
    VEHICLE_REGISTRATION_REMINDER_BATCH_SIZE: int = 100
    VEHICLE_REGISTRATION_REMINDER_TIMEZONE: str = 'UTC'
    VEHICLE_INSPECTION_REMINDER_LOCK_KEY: str = 'vehicle-inspection-reminder-lock'
    VEHICLE_INSPECTION_REMINDER_BATCH_SIZE: int = 100
    VEHICLE_INSPECTION_REMINDER_TIMEZONE: str = 'UTC'
    VEHICLE_INSPECTION_AUTO_PENDING_AFTER_DAYS: int = 30
    PAYMENT_RECONCILE_LEASE_SECONDS: int = 30
    CANCELLED_BOOKING_REFUND_LEASE_SECONDS: int = 30
    UNSTARTED_TRIP_CANCEL_LEASE_SECONDS: int = 30
    DRIVER_TRIP_REMINDER_LEASE_SECONDS: int = 30
    VEHICLE_REGISTRATION_REMINDER_LEASE_SECONDS: int = 30
    VEHICLE_INSPECTION_REMINDER_LEASE_SECONDS: int = 30
    RUN_BACKGROUND_JOBS: bool = False

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    APP_NAME: str = 'IncidentOps'
    APP_VERSION: str = '1.0.0'
    API_PREFIX: str = '/api/v1'
    DEFAULT_PLAN_CODE: str = 'free'


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
