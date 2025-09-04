from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uvicorn

app = FastAPI(title="Route Optimizer API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # NextJS dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Basic models
class DeliveryPoint(BaseModel):
    id: str
    address: str
    latitude: float
    longitude: float
    priority: int = 1
    time_window_start: str = "09:00"
    time_window_end: str = "17:00"

class OptimizeRouteRequest(BaseModel):
    delivery_points: List[DeliveryPoint]
    depot_lat: float
    depot_lng: float
    vehicle_capacity: int = 100

@app.get("/")
async def root():
    return {"message": "Route Optimizer API is running! 🚀"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "route-optimizer"}

@app.post("/optimize-route")
async def optimize_route(request: OptimizeRouteRequest):
    # Placeholder for now - we'll implement the actual algorithm later
    return {
        "message": "Route optimization endpoint working!",
        "points_received": len(request.delivery_points),
        "depot": {"lat": request.depot_lat, "lng": request.depot_lng}
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)