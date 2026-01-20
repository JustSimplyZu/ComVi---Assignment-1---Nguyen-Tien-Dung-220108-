import cv2
import numpy as np
from flask import Flask, Response, render_template_string
import process

app = Flask(__name__)

# ===== CAMERA =====
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise RuntimeError("Cannot open camera")

current_frame = None
captured_frame = None
processed_frame = None


# ===== FRAME GENERATOR (LIVE STREAM) =====
def generate_frames():
    global current_frame
    while True:
        success, frame = camera.read()
        if not success:
            break

        current_frame = frame.copy()

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n'
        )


# ===== IMAGE GENERATOR (STATIC FRAME) =====
def image_response(frame):
    if frame is None:
        return b''

    ret, buffer = cv2.imencode('.jpg', frame)
    return (
        b'--frame\r\n'
        b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n'
    )


# ===== WEB UI =====
@app.route('/')
def index():
    return render_template_string("""
    <html>
    <head>
        <title>Camera Capture & Processing</title>
    </head>
    <body>
        <h2>Live Camera</h2>
        <img src="/video_feed" width="640">

        <br><br>

        <form action="/capture" method="post">
            <button type="submit">📸 Capture Image</button>
        </form>

        <form action="/process" method="post">
            <button type="submit">⚙️ Process Image</button>
        </form>

        <h3>Captured (RAW)</h3>
        <img src="/captured_feed" width="320">

        <h3>Processed</h3>
        <img src="/processed_feed" width="320">
    </body>
    </html>
    """)


# ===== LIVE STREAM =====
@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ===== CAPTURE IMAGE =====
@app.route('/capture', methods=['POST'])
def capture():
    global captured_frame, processed_frame
    if current_frame is not None:
        captured_frame = current_frame.copy()
        processed_frame = None
    return ('', 204)


# ===== PROCESS IMAGE =====
@app.route('/process', methods=['POST'])
def process_image():
    global processed_frame
    if captured_frame is not None:
        processed = process.apply_filters(captured_frame)
        if len(processed.shape) == 2:
            processed = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
        processed_frame = processed
    return ('', 204)


# ===== CAPTURED IMAGE STREAM =====
@app.route('/captured_feed')
def captured_feed():
    return Response(
        image_response(captured_frame),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ===== PROCESSED IMAGE STREAM =====
@app.route('/processed_feed')
def processed_feed():
    return Response(
        image_response(processed_frame),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ===== MAIN =====
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
