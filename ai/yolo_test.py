from ultralytics import YOLO
import cv2

# Load YOLO model
model = YOLO("yolov8n.pt")

# Open webcam
cap = cv2.VideoCapture(0)

# Check camera
if not cap.isOpened():
    print("Camera not detected")
    exit()

while True:
    # Read frame
    ret, frame = cap.read()

    if not ret:
        print("Failed to grab frame")
        break

    # Run YOLO inference
    results = model(frame)

    detected_objects = []

    # Get detected object names
    for box in results[0].boxes:
        class_id = int(box.cls[0])

        class_name = model.names[class_id]

        detected_objects.append(class_name)

    # Automotive-style logic
    if "person" in detected_objects:
        print("WARNING: Person detected")

    if "car" in detected_objects:
        print("CRITICAL: Vehicle detected")

    if "truck" in detected_objects:
        print("ALERT: Truck detected")

    if "bus" in detected_objects:
        print("ALERT: Bus detected")

    # Draw detections
    annotated_frame = results[0].plot()

    # Show output
    cv2.imshow("YOLO Detection", annotated_frame)

    # ESC key to exit
    key = cv2.waitKey(1)

    if key == 27:
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()


