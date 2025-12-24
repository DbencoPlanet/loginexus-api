from typing import List
from app.schemas.shipment import ShipmentStopCreate
from app.core.utils import calculate_haversine_distance

class RouteOptimizer:
    
    @staticmethod
    def optimize_route(stops: List[ShipmentStopCreate]) -> List[ShipmentStopCreate]:
        """
        Reorders the stops to minimize total travel distance using 
        Nearest Neighbor heuristic.
        Assumes the first stop in the list is the FIXED starting point (Depot).
        """
        if len(stops) <= 2:
            return stops

        # 1. Start with the fixed depot
        optimized_route = [stops[0]]
        remaining_stops = stops[1:]

        current_stop = stops[0]

        # 2. Loop until no stops left
        while remaining_stops:
            nearest_stop = None
            min_dist = float('inf')

            # Find the closest unvisited stop to the current location
            for candidate in remaining_stops:
                dist = calculate_haversine_distance(
                    current_stop.latitude, current_stop.longitude,
                    candidate.latitude, candidate.longitude
                )
                
                if dist < min_dist:
                    min_dist = dist
                    nearest_stop = candidate

            # 3. Move to that stop
            optimized_route.append(nearest_stop)
            remaining_stops.remove(nearest_stop)
            current_stop = nearest_stop

        # 4. Re-assign sequence numbers based on new order
        for index, stop in enumerate(optimized_route):
            stop.sequence_number = index + 1
            
        return optimized_route