"""
InfectioTrace Utility Functions
Contains Haversine formula for geodesic distance calculation
"""

import math
from typing import Tuple


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
   
    # Earth's radius in kilometers
    EARTH_RADIUS_KM = 6371.0
    
    # Convert latitude and longitude from degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Calculate differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    # Distance in kilometers
    distance = EARTH_RADIUS_KM * c
    
    return distance


def calculate_cluster_radius(patients: list, center_lat: float, center_lon: float) -> float:
    
    if not patients:
        return 0.0
    
    max_distance = 0.0
    for patient in patients:
        distance = haversine_distance(center_lat, center_lon, patient.lat, patient.lng)
        max_distance = max(max_distance, distance)
    
    return max_distance


def get_distance_matrix(patients: list) -> list:
    
    n = len(patients)
    distance_matrix = [[0.0] * n for _ in range(n)]
    
    for i in range(n):
        for j in range(i + 1, n):
            dist = haversine_distance(
                patients[i].lat, patients[i].lng,
                patients[j].lat, patients[j].lng
            )
            distance_matrix[i][j] = dist
            distance_matrix[j][i] = dist
    
    return distance_matrix


def degrees_to_radians(degrees: float) -> float:
    """Convert degrees to radians"""
    return degrees * math.pi / 180


def radians_to_degrees(radians: float) -> float:
    """Convert radians to degrees"""
    return radians * 180 / math.pi


def calculate_bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlon_rad = math.radians(lon2 - lon1)
    
    x = math.sin(dlon_rad) * math.cos(lat2_rad)
    y = math.cos(lat1_rad) * math.sin(lat2_rad) - math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon_rad)
    
    bearing_rad = math.atan2(x, y)
    bearing_deg = math.degrees(bearing_rad)
    
    # Normalize to 0-360
    return (bearing_deg + 360) % 360


def get_bounding_box(lat: float, lon: float, distance_km: float) -> Tuple[float, float, float, float]:
    
    # Approximate degrees per km (varies by latitude)
    lat_km = 111.0
    lon_km = 111.0 * math.cos(math.radians(lat))
    
    delta_lat = distance_km / lat_km
    delta_lon = distance_km / lon_km
    
    return (
        lat - delta_lat,
        lat + delta_lat,
        lon - delta_lon,
        lon + delta_lon
    )
