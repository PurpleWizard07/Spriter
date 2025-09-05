// lib/api.ts
import { supabase } from './supabase'

const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'

// Types
export interface Vehicle {
    id: string
    user_id: string
    name: string
    vehicle_type: 'truck' | 'van' | 'car' | 'bike'
    capacity_weight?: number
    capacity_volume?: number
    fuel_consumption?: number
    speed_avg: number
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

export interface VehicleCreate {
    name: string
    vehicle_type: 'truck' | 'van' | 'car' | 'bike'
    capacity_weight?: number
    capacity_volume?: number
    fuel_consumption?: number
    speed_avg?: number
    cost_per_km?: number
}

export interface DeliveryPointCreate {
    name: string
    address: string
    latitude: number
    longitude: number
    contact_person?: string
    contact_phone?: string
    priority?: number
    time_window_start?: string
    time_window_end?: string
    service_duration?: number
    weight_demand?: number
    volume_demand?: number
    special_requirements?: string
    is_depot?: boolean
}

export interface UserStats {
    total_vehicles: number
    total_delivery_points: number
    total_routes_optimized: number
    total_distance_saved: number
    total_cost_saved: number
}

class ApiService {
    private async getAuthHeaders(): Promise<HeadersInit> {
        const { data: { session } } = await supabase.auth.getSession()

        if (!session?.user?.id) {
            throw new Error('User not authenticated')
        }

        return {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${session.user.id}`
        }
    }

    private async request<T>(
        endpoint: string,
        options: RequestInit = {}
    ): Promise<T> {
        const headers = await this.getAuthHeaders()

        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                ...headers,
                ...options.headers
            }
        })

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }))
            throw new Error(errorData.detail || `HTTP ${response.status}`)
        }

        return response.json()
    }

    // User Stats
    async getUserStats(): Promise<UserStats> {
        return this.request<UserStats>('/api/user/stats')
    }

    // Vehicle CRUD operations
    async getVehicles(): Promise<Vehicle[]> {
        return this.request<Vehicle[]>('/api/vehicles')
    }

    async createVehicle(vehicle: VehicleCreate): Promise<Vehicle> {
        return this.request<Vehicle>('/api/vehicles', {
            method: 'POST',
            body: JSON.stringify(vehicle)
        })
    }

    async updateVehicle(id: string, updates: Partial<VehicleCreate>): Promise<Vehicle> {
        return this.request<Vehicle>(`/api/vehicles/${id}`, {
            method: 'PUT',
            body: JSON.stringify(updates)
        })
    }

    async deleteVehicle(id: string): Promise<{ message: string }> {
        return this.request<{ message: string }>(`/api/vehicles/${id}`, {
            method: 'DELETE'
        })
    }

    // Delivery Point CRUD operations
    async getDeliveryPoints(): Promise<DeliveryPoint[]> {
        return this.request<DeliveryPoint[]>('/api/delivery-points')
    }

    async createDeliveryPoint(point: DeliveryPointCreate): Promise<DeliveryPoint> {
        return this.request<DeliveryPoint>('/api/delivery-points', {
            method: 'POST',
            body: JSON.stringify(point)
        })
    }

    async updateDeliveryPoint(id: string, updates: Partial<DeliveryPointCreate>): Promise<DeliveryPoint> {
        return this.request<DeliveryPoint>(`/api/delivery-points/${id}`, {
            method: 'PUT',
            body: JSON.stringify(updates)
        })
    }

    async deleteDeliveryPoint(id: string): Promise<{ message: string }> {
        return this.request<{ message: string }>(`/api/delivery-points/${id}`, {
            method: 'DELETE'
        })
    }

    // Route optimization
    async optimizeRoute(request: {
        delivery_point_ids: string[]
        vehicle_ids: string[]
        depot_point_id: string
        algorithm?: string
        session_name?: string
    }): Promise<any> {
        return this.request('/api/optimize-route', {
            method: 'POST',
            body: JSON.stringify(request)
        })
    }

    // Optimization history
    async getOptimizationSessions(limit: number = 10): Promise<any[]> {
        return this.request<any[]>(`/api/optimization-sessions?limit=${limit}`)
    }

    // Health check
    async healthCheck(): Promise<{ status: string; service: string; database: string }> {
        const response = await fetch(`${API_BASE_URL}/health`)
        return response.json()
    }
}

export const apiService = new ApiService()

// Error handling utility
export class ApiError extends Error {
    constructor(
        message: string,
        public statusCode?: number,
        public code?: string
    ) {
        super(message)
        this.name = 'ApiError'
    }
}

// React hooks for API calls
export const useApiCall = <T>(
    apiCall: () => Promise<T>,
    dependencies: any[] = []
) => {
    const [data, setData] = useState<T | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const execute = async () => {
        setLoading(true)
        setError(null)
        try {
            const result = await apiCall()
            setData(result)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        execute()
    }, dependencies)

    return { data, loading, error, refetch: execute }
}

// Import useState and useEffect for the hook
import { useState, useEffect } from 'react'