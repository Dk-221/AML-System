from fastapi import APIRouter
from app.api.v1.alerts import router as alerts_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.audit import router as audit_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cases import router as cases_router
from app.api.v1.customers import router as customers_router
from app.api.v1.detection import router as detection_router
from app.api.v1.investigations import router as investigations_router
from app.api.v1.reports import router as reports_router
from app.api.v1.risk import router as risk_router
from app.api.v1.screening import router as screening_router
from app.api.v1.transactions import router as transactions_router
from app.api.v1.users import router as users_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(transactions_router)
api_router.include_router(customers_router)
api_router.include_router(alerts_router)
api_router.include_router(detection_router)
api_router.include_router(risk_router)
api_router.include_router(investigations_router)
api_router.include_router(cases_router)
api_router.include_router(screening_router)
api_router.include_router(analytics_router)
api_router.include_router(reports_router)
api_router.include_router(audit_router)
