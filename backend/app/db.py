from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings

app_engine = create_engine(settings.database_url, pool_pre_ping=True)
analytics_engine = create_engine(settings.analytics_database_url, pool_pre_ping=True)

AppSession = sessionmaker(bind=app_engine, autoflush=False, expire_on_commit=False)
AnalyticsSession = sessionmaker(bind=analytics_engine, autoflush=False, expire_on_commit=False)
