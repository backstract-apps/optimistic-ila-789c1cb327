from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CleanerProfiles(BaseModel):
    full_name: str
    phone_number: str
    assigned_zone: Optional[str]=None
    employment_type: Optional[str]=None
    performance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCleanerProfiles(BaseModel):
    full_name: str
    phone_number: str
    assigned_zone: Optional[str]=None
    employment_type: Optional[str]=None
    performance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    user_id: int
    amount: float
    plan_name: str
    billing_month: str
    payment_method: Optional[str]=None
    status: Optional[str]=None
    invoice_url: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    user_id: int
    amount: float
    plan_name: str
    billing_month: str
    payment_method: Optional[str]=None
    status: Optional[str]=None
    invoice_url: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceLogs(BaseModel):
    vehicle_id: int
    cleaner_profile_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    service_date_dt: Any
    before_photo_url: Optional[str]=None
    after_photo_url: Optional[str]=None
    customer_rating: Optional[Union[int, float]]=None
    customer_comment: Optional[str]=None
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadServiceLogs(BaseModel):
    vehicle_id: int
    cleaner_profile_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    service_date_dt: Any
    before_photo_url: Optional[str]=None
    after_photo_url: Optional[str]=None
    customer_rating: Optional[Union[int, float]]=None
    customer_comment: Optional[str]=None
    check_in_dt: Optional[Any]=None
    check_out_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubscriptionPlans(BaseModel):
    plan_name: str
    vehicle_type: str
    monthly_price: float
    daily_service_included: Optional[Union[int, float]]=None
    washes_per_month: Optional[Union[int, float]]=None
    interior_cleaning: Optional[Union[int, float]]=None
    add_ons: Optional[str]=None
    is_combo: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptionPlans(BaseModel):
    plan_name: str
    vehicle_type: str
    monthly_price: float
    daily_service_included: Optional[Union[int, float]]=None
    washes_per_month: Optional[Union[int, float]]=None
    interior_cleaning: Optional[Union[int, float]]=None
    add_ons: Optional[str]=None
    is_combo: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    address_line: Optional[str]=None
    society_name: Optional[str]=None
    referral_code: Optional[str]=None
    loyalty_credits: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    address_line: Optional[str]=None
    society_name: Optional[str]=None
    referral_code: Optional[str]=None
    loyalty_credits: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Vehicles(BaseModel):
    user_id: int
    subscription_plan_id: Optional[Union[int, float]]=None
    vehicle_type: str
    make: Optional[str]=None
    model: Optional[str]=None
    color: Optional[str]=None
    parking_location: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVehicles(BaseModel):
    user_id: int
    subscription_plan_id: Optional[Union[int, float]]=None
    vehicle_type: str
    make: Optional[str]=None
    model: Optional[str]=None
    color: Optional[str]=None
    parking_location: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostCleanerProfiles(BaseModel):
    full_name: str = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=20)
    assigned_zone: Optional[str]=None
    employment_type: Optional[str]=None
    performance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCleanerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    full_name: str = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=20)
    assigned_zone: Optional[str]=None
    employment_type: Optional[str]=None
    performance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptionPlans(BaseModel):
    plan_name: str = Field(..., max_length=100)
    vehicle_type: str = Field(..., max_length=20)
    monthly_price: Any = Field(...)
    daily_service_included: Optional[Union[int, float]]=None
    washes_per_month: Optional[Union[int, float]]=None
    interior_cleaning: Optional[Union[int, float]]=None
    add_ons: Optional[str]=None
    is_combo: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    plan_name: str = Field(..., max_length=100)
    vehicle_type: str = Field(..., max_length=20)
    monthly_price: Any = Field(...)
    daily_service_included: Optional[Union[int, float]]=None
    washes_per_month: Optional[Union[int, float]]=None
    interior_cleaning: Optional[Union[int, float]]=None
    add_ons: Optional[str]=None
    is_combo: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceLogs(BaseModel):
    vehicle_id: Union[int, float] = Field(...)
    cleaner_profile_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    service_date_dt: str = Field(..., max_length=100)
    before_photo_url: Optional[str]=None
    after_photo_url: Optional[str]=None
    customer_rating: Optional[Union[int, float]]=None
    customer_comment: Optional[str]=None
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicles(BaseModel):
    user_id: Union[int, float] = Field(...)
    subscription_plan_id: Optional[Union[int, float]]=None
    vehicle_type: str = Field(..., max_length=20)
    make: Optional[str]=None
    model: Optional[str]=None
    color: Optional[str]=None
    parking_location: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehiclesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subscription_plan_id: Optional[Union[int, float]]=None
    vehicle_type: str = Field(..., max_length=20)
    make: Optional[str]=None
    model: Optional[str]=None
    color: Optional[str]=None
    parking_location: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=20)
    address_line: Optional[str]=None
    society_name: Optional[str]=None
    referral_code: Optional[str]=None
    loyalty_credits: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=20)
    address_line: Optional[str]=None
    society_name: Optional[str]=None
    referral_code: Optional[str]=None
    loyalty_credits: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    plan_name: str = Field(..., max_length=100)
    billing_month: str = Field(..., max_length=7)
    payment_method: Optional[str]=None
    status: Optional[str]=None
    invoice_url: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    plan_name: str = Field(..., max_length=100)
    billing_month: str = Field(..., max_length=7)
    payment_method: Optional[str]=None
    status: Optional[str]=None
    invoice_url: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    vehicle_id: Union[int, float] = Field(...)
    cleaner_profile_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    service_date_dt: str = Field(..., max_length=100)
    before_photo_url: Optional[str]=None
    after_photo_url: Optional[str]=None
    customer_rating: Optional[Union[int, float]]=None
    customer_comment: Optional[str]=None
    check_in_dt: Optional[str]=None
    check_out_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCleanerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_cleaner_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCleanerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_cleaner_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
