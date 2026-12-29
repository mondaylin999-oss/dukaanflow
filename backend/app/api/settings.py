from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_business
from app.db.session import get_db
from app.models import Business, BusinessSettings
from app.schemas.catalog import SettingsUpdate

router = APIRouter(prefix="/api/settings", tags=["settings"])

SUPPORTED_LANGUAGES = ["en", "hi"]


@router.get("")
def get_settings_endpoint(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    settings = db.query(BusinessSettings).filter(BusinessSettings.business_id == business.id).first()
    return {
        "business_name": business.name,
        "language": settings.language if settings else "en",
        "currency": settings.currency if settings else "INR",
        "low_stock_alerts": settings.low_stock_alerts if settings else True,
        "timezone": settings.timezone if settings else business.timezone,
        "supported_languages": SUPPORTED_LANGUAGES,
        "unsupported_language_fallback": "en",
    }


@router.patch("")
def update_settings(
    payload: SettingsUpdate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    settings = db.query(BusinessSettings).filter(BusinessSettings.business_id == business.id).first()
    if not settings:
        settings = BusinessSettings(business_id=business.id)
        db.add(settings)
        db.flush()
    data = payload.model_dump(exclude_unset=True)
    if "business_name" in data and data["business_name"]:
        business.name = data.pop("business_name")
    if "language" in data and data["language"] not in SUPPORTED_LANGUAGES:
        data["language"] = "en"
    for key, value in data.items():
        setattr(settings, key, value)
    db.commit()
    return get_settings_endpoint(business, db)
