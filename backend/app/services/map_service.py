import requests

class MapService:
    def __init__(self):
        # We will use Nominatim for geocoding a location to coordinates
        self.nominatim_url = "https://nominatim.openstreetmap.org/search"
        
    def get_coordinates(self, location_name: str) -> tuple:
        """Returns (latitude, longitude) for a given location name."""
        try:
            params = {
                'q': location_name,
                'format': 'json',
                'limit': 1
            }
            headers = {
                'User-Agent': 'SahaayaClaimAgent/1.0'
            }
            response = requests.get(self.nominatim_url, params=params, headers=headers)
            if response.status_code == 200 and len(response.json()) > 0:
                data = response.json()[0]
                return float(data['lat']), float(data['lon'])
        except Exception:
            pass
        # Default to a generic location in India if lookup fails
        return 20.5937, 78.9629

    def get_nearest_hospitals(self, lat: float, lon: float, scheme_id: str) -> list:
        """
        Mock implementation: Returns a list of nearby hospitals based on coordinates.
        In production, this would query an actual hospital directory DB using PostGIS or similar.
        """
        # Generating some mock hospitals around the given coordinates
        hospitals = [
            {
                "id": 1,
                "name": "District General Hospital",
                "lat": lat + 0.01,
                "lon": lon + 0.01,
                "distance_km": 1.2,
                "empanelled_schemes": [scheme_id],
                "hours": "24/7"
            },
            {
                "id": 2,
                "name": "City Care Center",
                "lat": lat - 0.015,
                "lon": lon + 0.02,
                "distance_km": 2.5,
                "empanelled_schemes": [scheme_id],
                "hours": "9 AM - 5 PM"
            }
        ]
        return hospitals

map_service = MapService()
