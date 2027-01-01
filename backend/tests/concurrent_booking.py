import asyncio
import httpx
import time

from collections import Counter
URL = "http://localhost:5000/api/v1/bookings/"
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NzgxNzI2fQ.c_ZrLCCuUdSdeg1blDuYFXIONIZZBkj8g25kZBuFrnI"
TOTAL_REQUESTS = 80
HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}
PAYLOAD = {
    "showtime_id": 1,
    "showtime_seat_ids": [18]
}

async def book_seat(client, request_id):

    start = time.perf_counter()

    try:

        response = await client.post(
            URL,
            json=PAYLOAD,
            headers=HEADERS
        )

        duration = time.perf_counter() - start

        print(
            f"Request {request_id}: "
            f"Status {response.status_code} | "
            f"Time {duration:.3f}s | "
            f"Response: {response.text}"
        )

        return response.status_code

    except httpx.RequestError as e:

        print(
            f"Request {request_id} failed: "
            f"{type(e).__name__}: {repr(e)}"
        )

        return "ERROR"

async def main():

    limits = httpx.Limits(
        max_connections=100,
        max_keepalive_connections=100
    )

    async with httpx.AsyncClient(
        timeout=100.0,
        limits=limits
    ) as client:

        start = time.perf_counter()

        tasks = [
            book_seat(client, i)
            for i in range(1, TOTAL_REQUESTS + 1)
        ]

        results = await asyncio.gather(*tasks)

        total_time = time.perf_counter() - start

        summary = Counter(results)

        print("\n----- TEST RESULTS -----")

        print("Total requests:", TOTAL_REQUESTS)
        print("Successful bookings:", summary[201])
        print("Rejected bookings:", summary[409])
        print("Other responses:", {
            code: count
            for code, count in summary.items()
            if code not in (201, 409)
        })
        print("Total time:", round(total_time, 3), "seconds")

        if summary[201] == 1 and summary[409] == TOTAL_REQUESTS - 1:
            print("CONCURRENCY TEST PASSED")
        else:
            print("CONCURRENCY TEST FAILED")


if __name__ == "__main__":
    asyncio.run(main())