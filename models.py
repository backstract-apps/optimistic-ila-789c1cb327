from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CleanerProfiles(Base):
    __tablename__ = "cleaner_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String)
    phone_number = Column(String)
    assigned_zone = Column(String, nullable=True)
    employment_type = Column(String, nullable=True)
    performance_score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    amount = Column(Float)
    plan_name = Column(String)
    billing_month = Column(String)
    payment_method = Column(String, nullable=True)
    status = Column(String, nullable=True)
    invoice_url = Column(String, nullable=True)
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceLogs(Base):
    __tablename__ = "service_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(Integer)
    cleaner_profile_id = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    service_date_dt = Column(DateTime, server_default=text_sql("now()"))
    before_photo_url = Column(String, nullable=True)
    after_photo_url = Column(String, nullable=True)
    customer_rating = Column(Integer, nullable=True)
    customer_comment = Column(String, nullable=True)
    check_in_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    check_out_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SubscriptionPlans(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_name = Column(String)
    vehicle_type = Column(String)
    monthly_price = Column(Float)
    daily_service_included = Column(Integer, nullable=True)
    washes_per_month = Column(Integer, nullable=True)
    interior_cleaning = Column(Integer, nullable=True)
    add_ons = Column(String, nullable=True)
    is_combo = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    phone_number = Column(String)
    address_line = Column(String, nullable=True)
    society_name = Column(String, nullable=True)
    referral_code = Column(String, nullable=True)
    loyalty_credits = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Vehicles(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    subscription_plan_id = Column(Integer, nullable=True)
    vehicle_type = Column(String)
    make = Column(String, nullable=True)
    model = Column(String, nullable=True)
    color = Column(String, nullable=True)
    parking_location = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


