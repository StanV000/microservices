from fastapi import FastAPI
import uuid
import uvicorn

app = FastAPI()
bookings = {}

@app.get("/")
def home(): 
    return {"message": "API Gateway is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/bookings")
def list_bookings():
    return {"bookings": bookings}

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str):
    if booking_id in bookings:
        return bookings[booking_id]
    return {"error": "Booking not found"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)