from dronekit import connect, VehicleMode, LocationGlobal, LocationGlobalRelative
import time
import pandas as pd
from pymavlink import mavutil

vehicle = mavutil.mavlink_connection("com5", baud=1500000)
print("Connected")
#vehicle.wait_heartbeat()
print(f"Heartbeat from target_system: {vehicle.target_system}, MAV_TYPE: {vehicle.mav_type}")
vehicle.mav.request_data_stream_send(
    vehicle.target_system,
    vehicle.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL,
    500,  # Hz
    1    # start
)
messages = {}
i = 0
t = time.time()
try:
    while True:
        msg = vehicle.recv_match(type=None, blocking=False)
        if msg:
            messages[i] = msg.to_dict()
            print(msg)
        else:
            pass
        i+=1
except KeyboardInterrupt:
    print("Saving CSV")
    print(time.time()-t)
    data = pd.DataFrame.from_dict(messages, orient="index")
    print(data["mavpackettype"].value_counts())
    print(data.shape)
    data.to_csv("Real_Time_Pixhawk_RAW_28-08-2025.csv")

