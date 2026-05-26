import can
import time

bus = can.interface.Bus(
    channel='vcan0',
    interface='socketcan'
)

while True:

    message = can.Message(
        arbitration_id=0x123,
        data=[1, 2, 3, 4],
        is_extended_id=False
    )

    bus.send(message)

    print("CAN message sent")

    time.sleep(1)
