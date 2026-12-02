import os
from datetime import date, timedelta
import httpx
from fastmcp import FastMCP

mcp = FastMCP("Intervals.icu MCP")

API_KEY = os.environ["INTERVALS_API_KEY"]
ATHLETE_ID = os.environ.get("INTERVALS_ATHLETE_ID", "0")
BASE_URL = f"https://intervals.icu/api/v1/athlete/{ATHLETE_ID}"
AUTH = ("API_KEY", API_KEY)

@mcp.tool()
async def get_recent_activities(days: int = 14) -> list[dict]:
    """Lấy danh sách các buổi tập từ Intervals.icu (đồng bộ từ Strava/Garmin) trong N ngày gần nhất."""
    newest = date.today().isoformat()
    oldest = (date.today() - timedelta(days=days)).isoformat()
    async with httpx.AsyncClient() as client:
        res = await client.get(
            f"{BASE_URL}/activities",
            auth=AUTH,
            params={"oldest": oldest, "newest": newest},
        )
        res.raise_for_status()
        return [
            {
                "id": a.get("id"),
                "name": a.get("name"),
                "type": a.get("type"),
                "date": a.get("start_date_local"),
                "distance_km": round((a.get("distance") or 0) / 1000, 2),
                "moving_time_min": round((a.get("moving_time") or 0) / 60, 1),
                "avg_hr": a.get("average_heartrate"),
                "max_hr": a.get("max_heartrate"),
                "cadence": a.get("average_cadence"),
                "avg_watts": a.get("icu_average_watts"),
                "training_load": a.get("icu_training_load"),
                "gear": a.get("gear", {}).get("name") if isinstance(a.get("gear"), dict) else None,
            }
            for a in res.json()
        ]

@mcp.tool()
async def get_fitness_summary(days: int = 7) -> list[dict]:
    """Lấy chỉ số tải tập luyện Fitness (CTL), Fatigue (ATL), Form (TSB) và HRV gần nhất."""
    newest = date.today().isoformat()
    oldest = (date.today() - timedelta(days=days)).isoformat()
    async with httpx.AsyncClient() as client:
        res = await client.get(
            f"{BASE_URL}/wellness",
            auth=AUTH,
            params={"oldest": oldest, "newest": newest},
        )
        res.raise_for_status()
        return [
            {
                "date": w.get("id"),
                "fitness_ctl": w.get("ctl"),
                "fatigue_atl": w.get("atl"),
                "ramp_rate": w.get("rampRate"),
                "resting_hr": w.get("restingHR"),
                "hrv": w.get("hrv"),
            }
            for w in res.json()
        ]

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    mcp.run(transport="http", host="0.0.0.0", port=port, path="/mcp")