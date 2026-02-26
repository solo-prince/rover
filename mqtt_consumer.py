import json
import paho.mqtt.client as mqtt
from models.vehicle_state import VehicleState
from engine.trip_manager import (
    check_trip_start, check_trip_end,
    start_trip, end_trip
)
from engine.event_detector import detect_events
from publisher.summary_publisher import publish_summary

vehicle_states = {}

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode())
    device_id = payload["device_id"]

    if device_id not in vehicle_states:
        vehicle_states[device_id] = VehicleState()

    state = vehicle_states[device_id]

    speed = payload.get("vehicle_speed_kmph", 0)
    timestamp = payload.get("timestamp")

    # Start trip
    if not state.trip_active and check_trip_start(payload):
        start_trip(state, timestamp)

    # During trip
    if state.trip_active:
        detect_events(state, speed)
        state.distance += speed / 3600  # approx

    # End trip
    if state.trip_active and check_trip_end(payload):
        publish_summary(client, device_id, state, timestamp)
        vehicle_states[device_id] = VehicleState()
        return

    state.prev_speed = speed
