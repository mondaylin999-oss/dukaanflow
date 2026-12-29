import os
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["DEMO_MODE"] = "true"
os.environ["SEED_DEMO_DATA"] = "false"
os.environ["OPENAI_API_KEY"] = ""
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from app.core.config import get_settings

get_settings.cache_clear()

from app.core.money import to_paise
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Business, BusinessMember, BusinessSettings, Customer, Product, User


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def create_business_user(db, email: str, business_name: str, password: str = "Password123!"):
    user = User(email=email, password_hash=hash_password(password), full_name=business_name)
    db.add(user)
    db.flush()
    business = Business(name=business_name, owner_id=user.id)
    db.add(business)
    db.flush()
    db.add(BusinessMember(business_id=business.id, user_id=user.id, role="owner"))
    db.add(BusinessSettings(business_id=business.id))
    db.commit()
    return user, business


def auth_header(client: TestClient, email: str, password: str = "Password123!") -> dict[str, str]:
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def shop(db_session):
    user, business = create_business_user(db_session, "shop@example.com", "Test Shop")
    customer = Customer(business_id=business.id, name="Raj", phone="999")
    db_session.add(customer)
    rice = Product(
        business_id=business.id,
        name="Rice",
        unit="kg",
        stock_quantity=Decimal("100"),
        min_stock=Decimal("20"),
        purchase_price_paise=to_paise("48"),
        selling_price_paise=to_paise("60"),
    )
    onions = Product(
        business_id=business.id,
        name="Onions",
        unit="kg",
        stock_quantity=Decimal("45"),
        min_stock=Decimal("10"),
        purchase_price_paise=to_paise("22"),
        selling_price_paise=to_paise("30"),
    )
    db_session.add_all([rice, onions])
    db_session.commit()
    return {"user": user, "business": business, "customer": customer, "rice": rice, "onions": onions}
