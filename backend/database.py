# database.py
import os
from supabase import create_client, Client
from typing import Optional, List, Dict, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not url or not key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        
        self.supabase: Client = create_client(url, key)
        logger.info("Connected to Supabase")
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile by ID"""
        try:
            response = self.supabase.table('user_profiles').select('*').eq('id', user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return None

    async def create_user_profile(self, user_id: str, email: str) -> Optional[Dict]:
        """Create a new user profile if it doesn't exist"""
        try:
            # First check if profile exists
            existing = await self.get_user_profile(user_id)
            if existing:
                return existing
            
            # Create new profile if it doesn't exist
            profile_data = {
                "id": user_id,
                "email": email,
                "created_at": "now()"
            }
            response = self.supabase.table('user_profiles').insert(profile_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating user profile: {e}")
            return None
    
    async def create_vehicle(self, vehicle_data: Dict) -> Optional[Dict]:
        """Create a new vehicle"""
        try:
            response = self.supabase.table('vehicles').insert(vehicle_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating vehicle: {e}")
            return None
    
    async def get_vehicles(self, user_id: str) -> List[Dict]:
        """Get all vehicles for a user"""
        try:
            response = self.supabase.table('vehicles').select('*').eq('user_id', user_id).eq('is_active', True).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error getting vehicles: {e}")
            return []
    
    async def update_vehicle(self, vehicle_id: str, updates: Dict) -> Optional[Dict]:
        """Update vehicle information"""
        try:
            response = self.supabase.table('vehicles').update(updates).eq('id', vehicle_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error updating vehicle: {e}")
            return None
    
    async def delete_vehicle(self, vehicle_id: str) -> bool:
        """Soft delete vehicle by setting is_active to False"""
        try:
            response = self.supabase.table('vehicles').update({'is_active': False}).eq('id', vehicle_id).execute()
            return bool(response.data)
        except Exception as e:
            logger.error(f"Error deleting vehicle: {e}")
            return False
    
    async def create_delivery_point(self, point_data: Dict) -> Optional[Dict]:
        """Create a new delivery point"""
        try:
            response = self.supabase.table('delivery_points').insert(point_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating delivery point: {e}")
            return None
    
    async def get_delivery_points(self, user_id: str) -> List[Dict]:
        """Get all delivery points for a user"""
        try:
            response = self.supabase.table('delivery_points').select('*').eq('user_id', user_id).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error getting delivery points: {e}")
            return []
    
    async def update_delivery_point(self, point_id: str, updates: Dict) -> Optional[Dict]:
        """Update delivery point information"""
        try:
            response = self.supabase.table('delivery_points').update(updates).eq('id', point_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error updating delivery point: {e}")
            return None
    
    async def delete_delivery_point(self, point_id: str) -> bool:
        """Delete delivery point"""
        try:
            response = self.supabase.table('delivery_points').delete().eq('id', point_id).execute()
            return bool(response.data)
        except Exception as e:
            logger.error(f"Error deleting delivery point: {e}")
            return False
    
    async def create_optimization_session(self, session_data: Dict) -> Optional[Dict]:
        """Create a new optimization session"""
        try:
            response = self.supabase.table('optimization_sessions').insert(session_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating optimization session: {e}")
            return None
    
    async def get_optimization_sessions(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get recent optimization sessions for a user"""
        try:
            response = (self.supabase.table('optimization_sessions')
                       .select('*')
                       .eq('user_id', user_id)
                       .order('created_at', desc=True)
                       .limit(limit)
                       .execute())
            return response.data or []
        except Exception as e:
            logger.error(f"Error getting optimization sessions: {e}")
            return []
    
    async def save_optimized_route(self, route_data: List[Dict]) -> bool:
        """Save optimized route results"""
        try:
            response = self.supabase.table('optimized_routes').insert(route_data).execute()
            return bool(response.data)
        except Exception as e:
            logger.error(f"Error saving optimized route: {e}")
            return False

# Global database instance
db = Database()