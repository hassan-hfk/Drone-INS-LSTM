import os
from pymavlink import mavutil 
import pandas as pd

log_bin_file = mavutil.mavlink_connection("LOGS/2025-08-15 15-30-52.bin")
messages = {}
i = 0
while True:
    msg = log_bin_file.recv_match(type=["ATT","XKF1","BARO","IMU","MODE","MAG"], blocking=False)
    if msg:
        messages[i] = msg.to_dict()
    else:
        break
    i+=1
df = pd.DataFrame.from_dict(messages, orient="index")
df = df.loc[:,["TimeUS","mavpackettype","Alt","Press","MagX","MagY","MagZ","I","GyrX","GyrY","GyrZ","AccX","AccY","AccZ","Roll","Pitch","Yaw","VN","VE","VD","PN","PE","PD"]]
df.to_csv("log_202.csv")
print(df.shape)

