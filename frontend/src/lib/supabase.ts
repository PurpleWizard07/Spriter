// lib/supabase.ts
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// Database type definitions
export interface UserProfile {
    id: string
    full_name?: string
    company_name?: string
    phone?: string
    created_at: string
    updated_at: string
}

export interface Vehicle {
    id: string
    user_id: string
    name: string
    vehicle_type: 'truck' | 'van' | 'car' | 'bike'
    capacity_weight?: number
    capacity_volume?: number
    fuel_consumption?: number
    speed_avg?: number
    cost_per_km?: number
    is_active: boolean
    created_at: string
    updated_at: string
}

export interface DeliveryPoint {
    id: string
    user_id: string
    name: string
    address: string
    latitude: number
    longitude: number
    contact_person?: string
    contact_phone?: string
    priority: number
    time_window_start: string
    time_window_end: string
    service_duration: number
    weight_demand?: number
    volume_demand?: number
    special_requirements?: string
    is_depot: boolean
    created_at: string
    updated_at: string
}

export interface OptimizationSession {
    id: string
    user_id: string
    session_name: string
    algorithm_used: string
    depot_point_id?: string
    total_distance?: number
    total_duration?: number
    total_cost?: number
    optimization_time?: number
    status: 'pending' | 'completed' | 'failed'
    created_at: string
    updated_at: string
}

export interface OptimizedRoute {
    id: string
    session_id: string
    vehicle_id: string
    route_order: number
    delivery_point_id: string
    estimated_arrival?: string
    estimated_departure?: string
    distance_from_previous?: number
    duration_from_previous?: number
    cumulative_weight?: number
    cumulative_volume?: number
    created_at: string
}