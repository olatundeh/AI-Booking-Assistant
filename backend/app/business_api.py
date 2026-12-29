from datetime import date

from fastapi import FastAPI

app = FastAPI(title="Booking Business API")

@app.get("/")
def root():
    return {
        "message": "Booking Business API",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "booking-business-api",
    }

FLIGHTS = [
    {
        "id": 101,
        "flight_number": "XYZ101",
        "airline": "XYZ Airlines",
        "origin": "LHR",
        "destination": "LOS",
        "departure_date": "2027-03-15",
        "price": 540,
        "currency": "GBP",
        "available_seats": 8,
    },
    {
        "id": 102,
        "flight_number": "XYZ102",
        "airline": "XYZ Airlines",
        "origin": "LHR",
        "destination": "LOS",
        "departure_date": "2027-03-15",
        "price": 620,
        "currency": "GBP",
        "available_seats": 3,
    },
]


@app.get("/api/flights")
def search_flights(
    origin: str,
    destination: str,
    departure_date: date,
):
    flights = [
        flight
        for flight in FLIGHTS
        if flight["origin"] == origin.upper()
        and flight["destination"] == destination.upper()
        and flight["departure_date"] == departure_date.isoformat()
        and flight["available_seats"] > 0
    ]

    return {
        "count": len(flights),
        "flights": flights,
    }