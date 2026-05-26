from ultralytics import YOLO
import cv2
import can
import time

# Load YOLO model
model = YOLO("yolov8n.pt")

# Setup CAN bus
bus = can.interface.Bus(
    channel='vcan0',
    interface='socketcan'
)

# Open webcam
cap = cv2.VideoCapture(0)

# Lower resolution for better performance
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Check camera
if not cap.isOpened():
    print("Camera not detected")
    exit()

frame_count = 0
start_time = time.time()

while True:

    # Read frame
    ret, frame = cap.read()

    if not ret:
        print("Failed to grab frame")
        break

    # Default frame before YOLO inference
    annotated_frame = frame

    frame_count += 1

    # Run inference every 3 frames
    if frame_count % 3 == 0:

        results = model(frame, verbose=False)

        detected_objects = []

        # Extract detected objects
        for box in results[0].boxes:

            class_id = int(box.cls[0])

            class_name = model.names[class_id]

            detected_objects.append(class_name)

        # PERSON DETECTED
        if "person" in detected_objects:

            print("WARNING: Person detected")

            msg = can.Message(
                arbitration_id=0x101,
                data=[1],
                is_extended_id=False
            )

            bus.send(msg)

        # CAR DETECTED
        if "car" in detected_objects:

            print("CRITICAL: Car detected")

            msg = can.Message(
                arbitration_id=0x102,
                data=[2],
                is_extended_id=False
            )

            bus.send(msg)

        # TRUCK DETECTED
        if "truck" in detected_objects:

            print("ALERT: Truck detected")

            msg = can.Message(
                arbitration_id=0x103,
                data=[3],
                is_extended_id=False
            )

            bus.send(msg)

        # BUS DETECTED
        if "bus" in detected_objects:

            print("ALERT: Bus detected")

            msg = can.Message(
                arbitration_id=0x104,
                data=[4],
                is_extended_id=False
            )

            bus.send(msg)

        # Draw detections
        annotated_frame = results[0].plot()

    # FPS calculation
    elapsed = time.time() - start_time
    fps = frame_count / elapsed

    # Display FPS
    cv2.putText(
        annotated_frame,
        f"FPS: {fps:.2f}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # Show video
    cv2.imshow("YOLO CAN Detection", annotated_frame)

    # ESC key exits
    key = cv2.waitKey(1)

    if key == 27:
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
bus.shutdown()
