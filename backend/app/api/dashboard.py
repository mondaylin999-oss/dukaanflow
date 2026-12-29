from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_business
from app.db.session import get_db
from app.models import Business, BusinessSettings
from app.services.dashboard import dashboard_summary, insights_summary
from app.services.reminders import refresh_reminders

router = APIRouter(tags=["dashboard"])


@router.get("/api/dashboard/summary")
def get_dashboard(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    refresh_reminders(db, business.id)
    db.commit()
    settings = db.query(BusinessSettings).filter(BusinessSettings.business_id == business.id).first()
    language = settings.language if settings else "en"
    return dashboard_summary(db, business, language)


@router.get("/api/insights/summary")
def get_insights(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    settings = db.query(BusinessSettings).filter(BusinessSettings.business_id == business.id).first()
    language = settings.language if settings else "en"
    return insights_summary(db, business, language)
