from typing import List
from app.schemas.shipment import ShipmentCreate, ShipmentStopCreate
from app.core.utils import calculate_haversine_distance

class PricingEngine:
    BASE_RATE = 150.00
    RATE_PER_MILE = 2.50
    RATE_PER_LB = 0.05

    @staticmethod
    def calculate_quote(shipment_data: ShipmentCreate) -> float:
        total_miles = 0.0
        
        # 1. Calculate total distance between stops
        # Sort stops by sequence just to be safe
        sorted_stops = sorted(shipment_data.stops, key=lambda x: x.sequence_number)
        
        for i in range(len(sorted_stops) - 1):
            start = sorted_stops[i]
            end = sorted_stops[i+1]
            
            dist = calculate_haversine_distance(
                start.latitude, start.longitude,
                end.latitude, end.longitude
            )
            total_miles += dist

        # 2. Calculate Costs
        distance_cost = total_miles * PricingEngine.RATE_PER_MILE
        weight_cost = shipment_data.total_weight * PricingEngine.RATE_PER_LB
        
        total_price = PricingEngine.BASE_RATE + distance_cost + weight_cost
        
        return round(total_price, 2)