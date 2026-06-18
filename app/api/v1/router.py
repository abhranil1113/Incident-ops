from fastapi import APIRouter
from app.api.v1.endpoints import auth, organizations, teams, services, incidents, alerts, notifications, payments, health

api_router = APIRouter()
api_router.include_router(auth.router, prefix='/auth', tags=['auth'])
api_router.include_router(organizations.router, prefix='/organizations', tags=['organizations'])
api_router.include_router(teams.router, prefix='/teams', tags=['teams'])
api_router.include_router(services.router, prefix='/services', tags=['services'])
api_router.include_router(incidents.router, prefix='/incidents', tags=['incidents'])
api_router.include_router(alerts.router, prefix='/alerts', tags=['alerts'])
api_router.include_router(notifications.router, prefix='/notifications', tags=['notifications'])
api_router.include_router(payments.router, prefix='/payments', tags=['payments'])
api_router.include_router(health.router, tags=['health'])
