from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def new_id() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def enum_type(enum_cls: type[enum.Enum], name: str) -> Enum:
    return Enum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        values_callable=lambda members: [member.value for member in members],
    )


class UUIDPKMixin:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)


class UserRole(str, enum.Enum):
    ADMIN = 'admin'
    MEMBER = 'member'
    OWNER = 'owner'


class IncidentSeverity(str, enum.Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class IncidentStatus(str, enum.Enum):
    OPEN = 'open'
    ACKNOWLEDGED = 'acknowledged'
    RESOLVED = 'resolved'
    CLOSED = 'closed'


class NotificationChannel(str, enum.Enum):
    EMAIL = 'email'
    SMS = 'sms'
    PUSH = 'push'
    SOCKET = 'socket'
    WEBHOOK = 'webhook'


class NotificationStatus(str, enum.Enum):
    PENDING = 'pending'
    SENT = 'sent'
    FAILED = 'failed'
    READ = 'read'


class PaymentStatus(str, enum.Enum):
    CREATED = 'created'
    PENDING = 'pending'
    PAID = 'paid'
    FAILED = 'failed'
    REFUNDED = 'refunded'


class SubscriptionStatus(str, enum.Enum):
    TRIAL = 'trial'
    ACTIVE = 'active'
    PAST_DUE = 'past_due'
    CANCELLED = 'cancelled'
    EXPIRED = 'expired'


class AlertStatus(str, enum.Enum):
    RECEIVED = 'received'
    TRIGGERED = 'triggered'
    PROCESSED = 'processed'
    FAILED = 'failed'


class EnvironmentType(str, enum.Enum):
    DEVELOPMENT = 'development'
    STAGING = 'staging'
    PRODUCTION = 'production'


class TeamRole(str, enum.Enum):
    MANAGER = 'manager'
    ENGINEER = 'engineer'
    VIEWER = 'viewer'


class AuditAction(str, enum.Enum):
    CREATE = 'create'
    UPDATE = 'update'
    DELETE = 'delete'
    LOGIN = 'login'
    LOGOUT = 'logout'
    ACKNOWLEDGE = 'acknowledge'
    RESOLVE = 'resolve'


class User(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'users'

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(enum_type(UserRole, 'user_role'), nullable=False, default=UserRole.MEMBER)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    sessions: Mapped[list['UserSession']] = relationship(back_populates='user', cascade='all, delete-orphan')
    notifications: Mapped[list['Notification']] = relationship(back_populates='user', cascade='all, delete-orphan')
    preferences: Mapped[list['NotificationPreference']] = relationship(back_populates='user', cascade='all, delete-orphan')

    __table_args__ = (
        CheckConstraint("name <> ''", name='ck_users_name_nonempty'),
        CheckConstraint("email <> ''", name='ck_users_email_nonempty'),
    )


class UserSession(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'user_sessions'

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    refresh_token_hash: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped['User'] = relationship(back_populates='sessions')

    __table_args__ = (Index('ix_user_sessions_user_id_expires_at', 'user_id', 'expires_at'),)


class Organization(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'organizations'

    name: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='RESTRICT'), nullable=False)

    teams: Mapped[list['Team']] = relationship(back_populates='organization', cascade='all, delete-orphan')
    services: Mapped[list['Service']] = relationship(back_populates='organization', cascade='all, delete-orphan')
    incidents: Mapped[list['Incident']] = relationship(back_populates='organization', cascade='all, delete-orphan')
    plans: Mapped[list['Plan']] = relationship(back_populates='organization', cascade='all, delete-orphan')
    subscriptions: Mapped[list['Subscription']] = relationship(back_populates='organization', cascade='all, delete-orphan')


class Team(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'teams'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    organization: Mapped['Organization'] = relationship(back_populates='teams')
    members: Mapped[list['TeamMember']] = relationship(back_populates='team', cascade='all, delete-orphan')
    owned_services: Mapped[list['ServiceOwnership']] = relationship(back_populates='team', cascade='all, delete-orphan')

    __table_args__ = (UniqueConstraint('organization_id', 'name', name='uq_teams_org_name'),)


class TeamMember(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'team_members'

    team_id: Mapped[str] = mapped_column(String(36), ForeignKey('teams.id', ondelete='CASCADE'), nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    role: Mapped[TeamRole] = mapped_column(enum_type(TeamRole, 'team_role'), nullable=False, default=TeamRole.ENGINEER)

    team: Mapped['Team'] = relationship(back_populates='members')

    __table_args__ = (UniqueConstraint('team_id', 'user_id', name='uq_team_members_team_user'),)


class Environment(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'environments'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    env_type: Mapped[EnvironmentType] = mapped_column(enum_type(EnvironmentType, 'environment_type'), nullable=False)

    __table_args__ = (UniqueConstraint('organization_id', 'name', name='uq_environments_org_name'),)


class Service(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'services'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    environment_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('environments.id', ondelete='SET NULL'), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    code: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    health_endpoint: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    organization: Mapped['Organization'] = relationship(back_populates='services')
    ownerships: Mapped[list['ServiceOwnership']] = relationship(back_populates='service', cascade='all, delete-orphan')
    incidents: Mapped[list['Incident']] = relationship(back_populates='service')
    alert_rules: Mapped[list['AlertRule']] = relationship(back_populates='service', cascade='all, delete-orphan')
    health_checks: Mapped[list['HealthCheck']] = relationship(back_populates='service', cascade='all, delete-orphan')

    __table_args__ = (
        UniqueConstraint('organization_id', 'code', name='uq_services_org_code'),
        Index('ix_services_org_name', 'organization_id', 'name'),
    )


class ServiceOwnership(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'service_ownerships'

    service_id: Mapped[str] = mapped_column(String(36), ForeignKey('services.id', ondelete='CASCADE'), nullable=False)
    team_id: Mapped[str] = mapped_column(String(36), ForeignKey('teams.id', ondelete='CASCADE'), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    service: Mapped['Service'] = relationship(back_populates='ownerships')
    team: Mapped['Team'] = relationship(back_populates='owned_services')

    __table_args__ = (UniqueConstraint('service_id', 'team_id', name='uq_service_ownership_service_team'),)


class Incident(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incidents'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    service_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('services.id', ondelete='SET NULL'), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[IncidentSeverity] = mapped_column(enum_type(IncidentSeverity, 'incident_severity'), nullable=False)
    status: Mapped[IncidentStatus] = mapped_column(enum_type(IncidentStatus, 'incident_status'), nullable=False, default=IncidentStatus.OPEN)
    created_by_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    organization: Mapped['Organization'] = relationship(back_populates='incidents')
    service: Mapped['Service | None'] = relationship(back_populates='incidents')
    events: Mapped[list['IncidentEvent']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    comments: Mapped[list['IncidentComment']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    assignments: Mapped[list['IncidentAssignment']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    tags: Mapped[list['IncidentTag']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    attachments: Mapped[list['IncidentAttachment']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    escalations: Mapped[list['IncidentEscalation']] = relationship(back_populates='incident', cascade='all, delete-orphan')
    sla: Mapped['IncidentSLA | None'] = relationship(back_populates='incident', uselist=False, cascade='all, delete-orphan')
    postmortem: Mapped['Postmortem | None'] = relationship(back_populates='incident', uselist=False, cascade='all, delete-orphan')

    __table_args__ = (Index('ix_incidents_org_service_status', 'organization_id', 'service_id', 'status'),)


class IncidentEvent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_events'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    actor_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)

    incident: Mapped['Incident'] = relationship(back_populates='events')


class IncidentComment(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_comments'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)

    incident: Mapped['Incident'] = relationship(back_populates='comments')


class IncidentAssignment(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_assignments'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False)
    assignee_user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='RESTRICT'), nullable=False)
    assigned_by_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    incident: Mapped['Incident'] = relationship(back_populates='assignments')

    __table_args__ = (Index('ix_incident_assignments_incident_active', 'incident_id', 'active'),)


class IncidentTag(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_tags'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False)
    tag: Mapped[str] = mapped_column(String(50), nullable=False)

    incident: Mapped['Incident'] = relationship(back_populates='tags')

    __table_args__ = (UniqueConstraint('incident_id', 'tag', name='uq_incident_tag'),)


class IncidentAttachment(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_attachments'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(120), nullable=True)

    incident: Mapped['Incident'] = relationship(back_populates='attachments')


class IncidentEscalation(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_escalations'

    incident_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=True)
    policy_name: Mapped[str] = mapped_column(String(120), nullable=False)
    level_no: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    target: Mapped[str] = mapped_column(String(255), nullable=False)
    triggered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    incident: Mapped['Incident | None'] = relationship(back_populates='escalations')


class IncidentSLA(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'incident_slas'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False, unique=True)
    ack_target_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    resolve_target_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=120)
    breached: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    incident: Mapped['Incident'] = relationship(back_populates='sla')


class Runbook(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'runbooks'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    service_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('services.id', ondelete='SET NULL'), nullable=True)


class Postmortem(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'postmortems'

    incident_id: Mapped[str] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='CASCADE'), nullable=False, unique=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    root_cause: Mapped[str] = mapped_column(Text, nullable=False)
    action_items: Mapped[str | None] = mapped_column(Text, nullable=True)

    incident: Mapped['Incident'] = relationship(back_populates='postmortem')


class AlertSource(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'alert_sources'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    secret_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class AlertRule(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'alert_rules'

    service_id: Mapped[str] = mapped_column(String(36), ForeignKey('services.id', ondelete='CASCADE'), nullable=False)
    source_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('alert_sources.id', ondelete='SET NULL'), nullable=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    expression: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[IncidentSeverity] = mapped_column(enum_type(IncidentSeverity, 'alert_rule_severity'), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    service: Mapped['Service'] = relationship(back_populates='alert_rules')


class AlertEvent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'alert_events'

    source_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('alert_sources.id', ondelete='SET NULL'), nullable=True)
    alert_rule_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('alert_rules.id', ondelete='SET NULL'), nullable=True)
    service_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('services.id', ondelete='SET NULL'), nullable=True)
    incident_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('incidents.id', ondelete='SET NULL'), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[AlertStatus] = mapped_column(enum_type(AlertStatus, 'alert_status'), nullable=False, default=AlertStatus.RECEIVED)

    __table_args__ = (Index('ix_alert_events_status_created', 'status', 'created_at'),)


class AlertWebhook(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'alert_webhooks'

    source_id: Mapped[str] = mapped_column(String(36), ForeignKey('alert_sources.id', ondelete='CASCADE'), nullable=False)
    endpoint: Mapped[str] = mapped_column(String(500), nullable=False)
    secret: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class MetricSnapshot(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'metric_snapshots'

    service_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('services.id', ondelete='SET NULL'), nullable=True)
    metric_name: Mapped[str] = mapped_column(String(120), nullable=False)
    metric_value: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False, server_default=text('0'))
    labels_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class HealthCheck(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'health_checks'

    service_id: Mapped[str] = mapped_column(String(36), ForeignKey('services.id', ondelete='CASCADE'), nullable=False)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False)
    is_healthy: Mapped[bool] = mapped_column(Boolean, nullable=False)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)

    service: Mapped['Service'] = relationship(back_populates='health_checks')


class ServiceStatusHistory(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'service_status_history'

    service_id: Mapped[str] = mapped_column(String(36), ForeignKey('services.id', ondelete='CASCADE'), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (Index('ix_service_status_history_service_created', 'service_id', 'created_at'),)


class Notification(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'notifications'

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    channel: Mapped[NotificationChannel] = mapped_column(enum_type(NotificationChannel, 'notification_channel'), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    data_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[NotificationStatus] = mapped_column(enum_type(NotificationStatus, 'notification_status'), nullable=False, default=NotificationStatus.PENDING)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped['User'] = relationship(back_populates='notifications')
    deliveries: Mapped[list['NotificationDelivery']] = relationship(back_populates='notification', cascade='all, delete-orphan')

    __table_args__ = (Index('ix_notifications_user_created', 'user_id', 'created_at'),)


class NotificationPreference(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'notification_preferences'

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    channel: Mapped[NotificationChannel] = mapped_column(enum_type(NotificationChannel, 'notification_pref_channel'), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    user: Mapped['User'] = relationship(back_populates='preferences')

    __table_args__ = (UniqueConstraint('user_id', 'channel', name='uq_notification_preferences_user_channel'),)


class NotificationDelivery(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'notification_deliveries'

    notification_id: Mapped[str] = mapped_column(String(36), ForeignKey('notifications.id', ondelete='CASCADE'), nullable=False)
    channel: Mapped[NotificationChannel] = mapped_column(enum_type(NotificationChannel, 'notification_delivery_channel'), nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[NotificationStatus] = mapped_column(enum_type(NotificationStatus, 'notification_delivery_status'), nullable=False, default=NotificationStatus.PENDING)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    notification: Mapped['Notification'] = relationship(back_populates='deliveries')


class RealtimeEvent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'realtime_events'

    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    room: Mapped[str] = mapped_column(String(255), nullable=False)
    event_name: Mapped[str] = mapped_column(String(120), nullable=False)
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class Plan(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'plans'

    organization_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default=text('0'))
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default='INR')
    interval: Mapped[str] = mapped_column(String(32), nullable=False, default='monthly')
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    organization: Mapped['Organization | None'] = relationship(back_populates='plans')

    __table_args__ = (UniqueConstraint('organization_id', 'code', name='uq_plans_org_code'),)


class Subscription(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'subscriptions'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey('plans.id', ondelete='RESTRICT'), nullable=False)
    status: Mapped[SubscriptionStatus] = mapped_column(enum_type(SubscriptionStatus, 'subscription_status'), nullable=False, default=SubscriptionStatus.TRIAL)
    current_period_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    current_period_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    external_subscription_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    organization: Mapped['Organization'] = relationship(back_populates='subscriptions')

    __table_args__ = (Index('ix_subscriptions_org_status', 'organization_id', 'status'),)


class Invoice(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'invoices'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    subscription_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('subscriptions.id', ondelete='SET NULL'), nullable=True)
    invoice_number: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    amount_due: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    amount_paid: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default=text('0'))
    status: Mapped[PaymentStatus] = mapped_column(enum_type(PaymentStatus, 'invoice_payment_status'), nullable=False, default=PaymentStatus.CREATED)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PaymentTransaction(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'payment_transactions'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    invoice_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('invoices.id', ondelete='SET NULL'), nullable=True)
    provider: Mapped[str] = mapped_column(String(50), nullable=False, default='razorpay')
    provider_order_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    provider_payment_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default='INR')
    status: Mapped[PaymentStatus] = mapped_column(enum_type(PaymentStatus, 'payment_transaction_status'), nullable=False, default=PaymentStatus.CREATED)
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (Index('ix_payment_transactions_org_status', 'organization_id', 'status'),)


class PaymentWebhookEvent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'payment_webhook_events'

    provider: Mapped[str] = mapped_column(String(50), nullable=False, default='razorpay')
    event_name: Mapped[str] = mapped_column(String(120), nullable=False)
    signature: Mapped[str | None] = mapped_column(String(255), nullable=True)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    processed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class UsageRecord(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'usage_records'

    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False)
    metric_name: Mapped[str] = mapped_column(String(120), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    window_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    window_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditLog(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = 'audit_logs'

    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    organization_id: Mapped[str | None] = mapped_column(String(36), ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True)
    action: Mapped[AuditAction] = mapped_column(enum_type(AuditAction, 'audit_action'), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(120), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (Index('ix_audit_logs_user_created', 'user_id', 'created_at'),)
