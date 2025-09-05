// components/ApiTestComponent.tsx
'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { apiService, Vehicle, DeliveryPoint, UserStats } from '@/lib/api'
import { CheckCircle, XCircle, Loader2, Database, Server, Route } from 'lucide-react'

export default function ApiTestComponent() {
  const [healthStatus, setHealthStatus] = useState<any>(null)
  const [userStats, setUserStats] = useState<UserStats | null>(null)
  const [vehicles, setVehicles] = useState<Vehicle[]>([])
  const [deliveryPoints, setDeliveryPoints] = useState<DeliveryPoint[]>([])
  const [loading, setLoading] = useState(false)
  const [errors, setErrors] = useState<string[]>([])

  const runHealthCheck = async () => {
    try {
      const health = await apiService.healthCheck()
      setHealthStatus(health)
      return true
    } catch (error) {
      setErrors(prev => [...prev, `Health check failed: ${error}`])
      return false
    }
  }

  const runUserStatsTest = async () => {
    try {
      const stats = await apiService.getUserStats()
      setUserStats(stats)
      return true
    } catch (error) {
      setErrors(prev => [...prev, `User stats failed: ${error}`])
      return false
    }
  }

  const runVehicleTest = async () => {
    try {
      // Test creating a vehicle
      const newVehicle = await apiService.createVehicle({
        name: 'Test Truck',
        vehicle_type: 'truck',
        capacity_weight: 1000,
        speed_avg: 40,
        cost_per_km: 2.5
      })

      // Test getting vehicles
      const allVehicles = await apiService.getVehicles()
      setVehicles(allVehicles)

      // Test updating the vehicle
      await apiService.updateVehicle(newVehicle.id, {
        name: 'Updated Test Truck'
      })

      return true
    } catch (error) {
      setErrors(prev => [...prev, `Vehicle test failed: ${error}`])
      return false
    }
  }

  const runDeliveryPointTest = async () => {
    try {
      // Test creating a delivery point
      const newPoint = await apiService.createDeliveryPoint({
        name: 'Test Location',
        address: 'Test Address, City',
        latitude: 40.7128,
        longitude: -74.0060,
        priority: 2,
        is_depot: false
      })

      // Test getting delivery points
      const allPoints = await apiService.getDeliveryPoints()
      setDeliveryPoints(allPoints)

      return true
    } catch (error) {
      setErrors(prev => [...prev, `Delivery point test failed: ${error}`])
      return false
    }
  }

  const runAllTests = async () => {
    setLoading(true)
    setErrors([])
    
    console.log('🧪 Running API tests...')
    
    const healthOk = await runHealthCheck()
    if (!healthOk) {
      setLoading(false)
      return
    }

    await runUserStatsTest()
    await runVehicleTest()
    await runDeliveryPointTest()
    
    setLoading(false)
    console.log('✅ API tests completed!')
  }

  const StatusIcon = ({ success }: { success: boolean }) => (
    success ? 
      <CheckCircle className="h-5 w-5 text-green-600" /> : 
      <XCircle className="h-5 w-5 text-red-600" />
  )

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Database className="h-6 w-6" />
            <span>API Connection Test</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Button 
            onClick={runAllTests} 
            disabled={loading}
            className="w-full"
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Running Tests...
              </>
            ) : (
              'Run All API Tests'
            )}
          </Button>

          {errors.length > 0 && (
            <div className="space-y-2">
              <h4 className="font-medium text-red-600">Errors:</h4>
              {errors.map((error, index) => (
                <div key={index} className="text-sm text-red-600 bg-red-50 p-2 rounded">
                  {error}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Health Status */}
      {healthStatus && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Server className="h-5 w-5" />
              <span>Backend Health</span>
              <StatusIcon success={healthStatus.status === 'healthy'} />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <Badge variant={healthStatus.status === 'healthy' ? 'default' : 'destructive'}>
                  {healthStatus.status}
                </Badge>
                <p className="text-sm text-gray-600 mt-1">API Status</p>
              </div>
              <div className="text-center">
                <Badge variant="default">{healthStatus.service}</Badge>
                <p className="text-sm text-gray-600 mt-1">Service</p>
              </div>
              <div className="text-center">
                <Badge variant="default">{healthStatus.database}</Badge>
                <p className="text-sm text-gray-600 mt-1">Database</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* User Stats */}
      {userStats && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Route className="h-5 w-5" />
              <span>User Statistics</span>
              <StatusIcon success={true} />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {userStats.total_vehicles}
                </div>
                <p className="text-sm text-gray-600">Vehicles</p>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {userStats.total_delivery_points}
                </div>
                <p className="text-sm text-gray-600">Delivery Points</p>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">
                  {userStats.total_routes_optimized}
                </div>
                <p className="text-sm text-gray-600">Routes Optimized</p>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-orange-600">
                  ₹{userStats.total_cost_saved.toFixed(0)}
                </div>
                <p className="text-sm text-gray-600">Cost Saved</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Vehicles */}
      {vehicles.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Test Vehicles Created</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {vehicles.map(vehicle => (
                <div key={vehicle.id} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                  <div>
                    <span className="font-medium">{vehicle.name}</span>
                    <span className="text-sm text-gray-600 ml-2">({vehicle.vehicle_type})</span>
                  </div>
                  <Badge variant="outline">
                    {vehicle.capacity_weight}kg capacity
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Delivery Points */}
      {deliveryPoints.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Test Delivery Points Created</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {deliveryPoints.map(point => (
                <div key={point.id} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                  <div>
                    <span className="font-medium">{point.name}</span>
                    <span className="text-sm text-gray-600 block">{point.address}</span>
                  </div>
                  <Badge variant={point.is_depot ? 'default' : 'secondary'}>
                    {point.is_depot ? 'Depot' : 'Delivery'}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}