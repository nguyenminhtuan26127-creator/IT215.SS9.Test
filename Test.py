from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime, timezone

app = FastAPI(title="Flight Manager API")

flights_db = [
    {
        "id": 1,
        "flight_number": "VN-213",
        "destination": "Da Nang",
        "available_seats": 45,
        "status": "scheduled",
        "created_at": "2026-07-01T06:00:00Z"
    },
    {
        "id": 2,
        "flight_number": "VJ-122",
        "destination": "Phu Quoc",
        "available_seats": 12,
        "status": "scheduled",
        "created_at": "2026-07-01T07:30:00Z"
    }
]

class FlightCreate(BaseModel):
    flight_number: str = Field(
        min_length=5,
        max_length=10,
        strip_whitespace=True,
        description="Số hiệu chuyến bay"
    )

    destination: str = Field(
        min_length=1,
        strip_whitespace=True,
        description="Điểm đến"
    )

    available_seats: int = Field(
        ge=1,
        description="Số ghế còn trống"
    )


def response(
    status_code: int,
    message: str,
    data,
    error,
    path: str
):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": path
    }


# GET 
@app.get("/flights", tags = ["Flights"], status_code = status.HTTP_200_OK)
def get_flights():
    return response(
        200,
        "Lấy danh sách chuyến bay thành công!",
        flights_db,
        None,
        "/flights"
    )


# POST
@app.post("/flights", status_code=status.HTTP_201_CREATED, tags=["Flights"])
def create_flight(flight: FlightCreate):

    for item in flights_db:
        if item["flight_number"].lower() == flight.flight_number.lower():
            raise HTTPException(
                status_code=400,
                detail=response(
                    400,
                    "Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    None,
                    "ERR-AIR-01: Flight number conflict in current active schedule database.",
                    "/flights"
                )
            )

    new_flight = {
        "id": len(flights_db) + 1,
        "flight_number": flight.flight_number,
        "destination": flight.destination,
        "available_seats": flight.available_seats,
        "status": "scheduled",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }

    flights_db.append(new_flight)

    return response(
        201,
        "Khởi tạo chuyến bay mới thành công!",
        new_flight,
        None,
        "/flights"
    )


# DELETE 
@app.delete("/flights/{flight_id}", status_code=status.HTTP_200_OK, tags=["Flights"])
def delete_flight(flight_id: int):

    for flight in flights_db:
        if flight["id"] == flight_id:
            flights_db.remove(flight)

            return response(
                200,
                "Hủy chuyến bay thành công!",
                None,
                None,
                f"/flights/{flight_id}"
            )

    raise HTTPException(
        status_code=404,
        detail=response(
            404,
            "Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
            None,
            "ERR-AIR-02: Target flight ID is missing from system scope.",
            f"/flights/{flight_id}"
        )
    )