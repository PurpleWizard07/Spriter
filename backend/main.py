# main.py
from fastapi import FastAPI, HTTPException, Depends, Header, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our modules
from database import db
from models import (
    VehicleCreate, VehicleUpdate, VehicleResponse,
    DeliveryPointCreate, DeliveryPointUpdate, DeliveryPointResponse,
    OptimizeRouteRequest, OptimizationResult, UserStats, ErrorResponse
)

app = FastAPI(
    title="Route Optimizer API",
    description="Smart delivery route optimization API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get user ID from Authorization header
async def get_current_user_id(authorization: str = Header(None)):
    """Extract user ID and ensure user profile exists"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )
    
    try:
        # Here you would normally decode the JWT token to get user_id and email
        # For now, we'll use the token directly as the user_id
        user_id = authorization.replace("Bearer ", "")
        
        # Ensure user profile exists
        profile = await db.create_user_profile(user_id, "user@example.com")
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create or retrieve user profile"
            )
        
        return user_id
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing authentication: {str(e)}"
        )
    
    # For now, we'll accept a simple user ID in the header
    # In production, you'd verify the JWT token here
    try:
        # Expected format: "Bearer user_id" or just "user_id"
        user_id = authorization.replace("Bearer ", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization format"
            )
        return user_id
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization token"
        )

# Health check endpoints
@app.get("/")
async def root():
    return {
        "message": "Route Optimizer API is running! 🚀",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "route-optimizer",
        "database": "connected"
    }

# User endpoints
@app.get("/api/user/stats", response_model=UserStats)
async def get_user_stats(user_id: str = Depends(get_current_user_id)):
    """Get user statistics"""
    try:
        vehicles = await db.get_vehicles(user_id)
        delivery_points = await db.get_delivery_points(user_id)
        optimization_sessions = await db.get_optimization_sessions(user_id)
        
        return UserStats(
            total_vehicles=len(vehicles),
            total_delivery_points=len(delivery_points),
            total_routes_optimized=len(optimization_sessions),
            total_distance_saved=0.0,  # TODO: Calculate from analytics
            total_cost_saved=0.0  # TODO: Calculate from analytics
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Vehicle CRUD endpoints
@app.post("/api/vehicles", response_model=VehicleResponse)
async def create_vehicle(
    vehicle: VehicleCreate,
    user_id: str = Depends(get_current_user_id)
):
    """Create a new vehicle"""
    try:
        vehicle_data = vehicle.dict()
        vehicle_data["user_id"] = user_id
        
        result = await db.create_vehicle(vehicle_data)
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create vehicle")
        
        return VehicleResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/vehicles", response_model=List[VehicleResponse])
async def get_vehicles(user_id: str = Depends(get_current_user_id)):
    """Get all user vehicles"""
    try:
        vehicles = await db.get_vehicles(user_id)
        return [VehicleResponse(**vehicle) for vehicle in vehicles]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: str,
    vehicle_update: VehicleUpdate,
    user_id: str = Depends(get_current_user_id)
):
    """Update a vehicle"""
    try:
        # Only include non-None fields in update
        update_data = {k: v for k, v in vehicle_update.dict().items() if v is not None}
        
        result = await db.update_vehicle(vehicle_id, update_data)
        if not result:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        
        return VehicleResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/vehicles/{vehicle_id}")
async def delete_vehicle(
    vehicle_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Delete a vehicle"""
    try:
        success = await db.delete_vehicle(vehicle_id)
        if not success:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        
        return {"message": "Vehicle deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Delivery Points CRUD endpoints
@app.post("/api/delivery-points", response_model=DeliveryPointResponse)
async def create_delivery_point(
    point: DeliveryPointCreate,
    user_id: str = Depends(get_current_user_id)
):
    """Create a new delivery point"""
    try:
        point_data = point.dict()
        point_data["user_id"] = user_id
        
        result = await db.create_delivery_point(point_data)
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create delivery point")
        
        return DeliveryPointResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/delivery-points", response_model=List[DeliveryPointResponse])
async def get_delivery_points(user_id: str = Depends(get_current_user_id)):
    """Get all user delivery points"""
    try:
        points = await db.get_delivery_points(user_id)
        return [DeliveryPointResponse(**point) for point in points]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/delivery-points/{point_id}", response_model=DeliveryPointResponse)
async def update_delivery_point(
    point_id: str,
    point_update: DeliveryPointUpdate,
    user_id: str = Depends(get_current_user_id)
):
    """Update a delivery point"""
    try:
        # Only include non-None fields in update
        update_data = {k: v for k, v in point_update.dict().items() if v is not None}
        
        result = await db.update_delivery_point(point_id, update_data)
        if not result:
            raise HTTPException(status_code=404, detail="Delivery point not found")
        
        return DeliveryPointResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/delivery-points/{point_id}")
async def delete_delivery_point(
    point_id: str,
    user_id: str = Depends(get_current_user_id)
):
    """Delete a delivery point"""
    try:
        success = await db.delete_delivery_point(point_id)
        if not success:
            raise HTTPException(status_code=404, detail="Delivery point not found")
        
        return {"message": "Delivery point deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route optimization endpoint (placeholder for now)
@app.post("/api/optimize-route", response_model=dict)
async def optimize_route(
    request: OptimizeRouteRequest,
    user_id: str = Depends(get_current_user_id)
):
    """Optimize route - placeholder implementation"""
    try:
        # TODO: Implement actual optimization logic
        session_data = {
            "user_id": user_id,
            "session_name": request.session_name or f"Route {len(await db.get_optimization_sessions(user_id)) + 1}",
            "algorithm_used": request.algorithm,
            "depot_point_id": request.depot_point_id,
            "status": "completed"
        }
        
        session = await db.create_optimization_session(session_data)
        
        return {
            "message": "Route optimization completed",
            "session_id": session["id"] if session else None,
            "algorithm": request.algorithm,
            "delivery_points": len(request.delivery_point_ids),
            "vehicles": len(request.vehicle_ids)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Optimization history endpoint
@app.get("/api/optimization-sessions", response_model=List[dict])
async def get_optimization_sessions(
    limit: int = 10,
    user_id: str = Depends(get_current_user_id)
):
    """Get user's optimization history"""
    try:
        sessions = await db.get_optimization_sessions(user_id, limit)
        return sessions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Error handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)