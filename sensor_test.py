import asyncio
import math
import mavsdk_grpc as mavsdk
from mavsdk_grpc import System


ALERT_DISTANCE_M = 1.5

def classify_sensor(orientation) -> str:
    """Identify which sensor sent the reading based on MAVSDK EulerAngle orientation."""
    if orientation == 25:
        return "Down"
    elif orientation == 0:
        return "Forward"
    elif orientation == 6:
        return "Left"
    elif orientation == 2:
        return "Right"
    elif orientation == 24:
        return "Up"
    return "Other"



async def main():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Waiting for PX4 SITL connection...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected to PX4!")
            break

    async for sensor in drone.telemetry.distance_sensor():
        dist_m = sensor.current_distance_m
        max_m = sensor.maximum_distance_m

        # Ignore NaN / out-of-range ("inf") readings
        if math.isnan(dist_m) or math.isinf(dist_m) or dist_m >= max_m:
            continue

        direction = classify_sensor(sensor.orientation)

        # Ignore downward terrain sensor (Instance 0)
        if direction in ("Down", "Other"):
            continue

        # Trigger conditional logic when an obstacle is within threshold
        if dist_m < ALERT_DISTANCE_M:
            if direction == "Forward":
                print(f"[FRONT ALERT] Obstacle {dist_m:.2f} m ahead!")
            elif direction == "Left":
                print(f"[LEFT ALERT] Obstacle {dist_m:.2f} m to the left!")
            elif direction == "Right":
                print(f"[RIGHT ALERT] Obstacle {dist_m:.2f} m to the right!")
            elif direction == "Up":
                print(f"[CEILING ALERT] Obstacle {dist_m:.2f} m above!")


if __name__ == "__main__":
    asyncio.run(main())
