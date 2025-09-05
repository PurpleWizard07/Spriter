# models.py
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, time
from enum import Enum

class VehicleType(str, Enum):
    TRUCK = "truck"
    VAN = "van"
    CAR = "car"
    BIKE = "bike"

class Priority(int, Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

class OptimizationStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

# Request Models
class VehicleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    vehicle_type: VehicleType
    capacity_weight: Optional[float] = Field(None, gt=0)
    capacity_volume: Optional[float] = Field(None, gt=0)
    fuel_consumption: Optional[float] = Field(None, gt=0)
    speed_avg: Optional[float] = Field(40, gt=0)
    cost_per_km: Optional[float] = Field(None, ge=0)

class VehicleUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    vehicle_type: Optional[VehicleType] = None
    capacity_weight: Optional[float] = Field(None, gt=0)
    capacity_volume: Optional[float] = Field(None, gt=0)
    fuel_consumption: Optional[float] = Field(None, gt=0)
    speed_avg: Optional[float] = Field(None, gt=0)
    cost_per_km: Optional[float] = Field(None, ge=0)
    is_active: Optional[bool] = None

class DeliveryPointCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    address: str = Field(..., min_length=1, max_length=255)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    contact_person: Optional[str] = Field(None, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=20)
    priority: Priority = Priority.LOW
    time_window_start: Optional[str] = Field("09:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    time_window_end: Optional[str] = Field("17:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    service_duration: Optional[int] = Field(15, gt=0)
    weight_demand: Optional[float] = Field(0, ge=0)
    volume_demand: Optional[float] = Field(0, ge=0)
    special_requirements: Optional[str] = Field(None, max_length=500)
    is_depot: Optional[bool] = False

class DeliveryPointUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    address: Optional[str] = Field(None, min_length=1, max_length=255)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    contact_person: Optional[str] = Field(None, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=20)
    priority: Optional[Priority] = None
    time_window_start: Optional[str] = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    time_window_end: Optional[str] = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    service_duration: Optional[int] = Field(None, gt=0)
    weight_demand: Optional[float] = Field(None, ge=0)
    volume_demand: Optional[float] = Field(None, ge=0)
    special_requirements: Optional[str] = Field(None, max_length=500)

class OptimizeRouteRequest(BaseModel):
    delivery_point_ids: List[str] = Field(..., min_items=2)
    vehicle_ids: List[str] = Field(..., min_items=1)
    depot_point_id: str
    algorithm: str = Field("ortools", pattern=r"^(ortools|nearest_neighbor|genetic|simulated_annealing)$")
    session_name: Optional[str] = Field(None, max_length=100)

# Response Models
class VehicleResponse(BaseModel):
    id: str
    user_id: str
    name: str
    vehicle_type: str
    capacity_weight: Optional[float]
    capacity_volume: Optional[float]
    fuel_consumption: Optional[float]
    speed_avg: float
    cost_per_km: Optional[float]
    is_active: bool
    created_at: str
    updated_at: str

class DeliveryPointResponse(BaseModel):
    id: str
    user_id: str
    name: str
    address: str
    latitude: float
    longitude: float
    contact_person: Optional[str]
    contact_phone: Optional[str]
    priority: int
    time_window_start: str
    time_window_end: str
    service_duration: int
    weight_demand: Optional[float]
    volume_demand: Optional[float]
    special_requirements: Optional[str]
    is_depot: bool
    created_at: str
    updated_at: str

class RouteStop(BaseModel):
    delivery_point_id: str
    route_order: int
    estimated_arrival: Optional[str]
    estimated_departure: Optional[str]
    distance_from_previous: Optional[float]
    duration_from_previous: Optional[int]
    cumulative_weight: Optional[float]
    cumulative_volume: Optional[float]

class OptimizedRouteResponse(BaseModel):
    vehicle_id: str
    stops: List[RouteStop]
    total_distance: float
    total_duration: int
    total_weight: float
    total_volume: float

class OptimizationResult(BaseModel):
    session_id: str
    session_name: str
    algorithm_used: str
    total_distance: float
    total_duration: int
    total_cost: Optional[float]
    optimization_time: float
    status: str
    routes: List[OptimizedRouteResponse]
    created_at: str

class UserStats(BaseModel):
    total_vehicles: int
    total_delivery_points: int
    total_routes_optimized: int
    total_distance_saved: float
    total_cost_saved: float

# Error Response Model
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None