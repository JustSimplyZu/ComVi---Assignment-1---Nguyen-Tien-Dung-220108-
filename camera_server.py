import cv2
from flask import Flask, Response, render_template_string
import process

app = Flask(__name__)

# ================= CAMERA =================
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise RuntimeError("Cannot open camera")

current_frame = None
captured_frame_1 = None
processed_frame_1 = None


# ================= STREAM =================
def generate_frames():
    global current_frame
    while True:
        success, frame = camera.read()
        if not success:
            break

        current_frame = frame.copy()
        _, buffer = cv2.imencode('.jpg', frame)

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            buffer.tobytes() + b'\r\n'
        )


@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ================= CAPTURE / PROCESS =================
@app.route('/capture/1', methods=['POST'])
def capture_1():
    global captured_frame_1, processed_frame_1
    if current_frame is not None:
        captured_frame_1 = current_frame.copy()
        processed_frame_1 = None
    return ('', 204)


@app.route('/process/1', methods=['POST'])
def process_1():
    global processed_frame_1
    if captured_frame_1 is not None:
        out = process.apply_filters(captured_frame_1)
        if len(out.shape) == 2:
            out = cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)
        processed_frame_1 = out
    return ('', 204)


def single_image(frame):
    if frame is None:
        return b''
    _, buffer = cv2.imencode('.jpg', frame)
    return (
        b'--frame\r\n'
        b'Content-Type: image/jpeg\r\n\r\n' +
        buffer.tobytes() + b'\r\n'
    )


@app.route('/captured/1')
def captured_1():
    return Response(
        single_image(captured_frame_1),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/processed/1')
def processed_1():
    return Response(
        single_image(processed_frame_1),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ================= UI =================
@app.route('/')
def index():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Multi-Camera HTTP System</title>

    <style>
        body {
            font-family: Arial;
            margin: 15px;
        }

        h2 {
            text-align: center;
        }

        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            height: calc(100vh - 80px);
        }

        .panel {
            border: 1px solid #aaa;
            padding: 10px;
            display: flex;
            flex-direction: column;
        }

        input {
            width: 100%;
            padding: 6px;
            margin-bottom: 5px;
        }

        button {
            margin: 4px 0;
        }

        img {
            width: 100%;
            border: 1px solid #ccc;
            object-fit: contain;
        }

        .live {
            flex: 1.2;
        }

        .bottom {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-top: 8px;
            flex: 0.8;
        }

        .block h4 {
            margin: 4px 0;
            text-align: center;
            font-size: 14px;
        }
    </style>

    <script>
        function startCamera(id) {
            const url = document.getElementById("url" + id).value;
            if (!url) return;
            document.getElementById("live" + id).src = url;
        }

        function capture(id) {
            fetch("/capture/" + id, { method: "POST" })
                .then(() => refresh(id));
        }

        function processImage(id) {
            fetch("/process/" + id, { method: "POST" })
                .then(() => refresh(id));
        }

        function refresh(id) {
            const t = new Date().getTime();
            document.getElementById("raw" + id).src = "/captured/" + id + "?t=" + t;
            document.getElementById("proc" + id).src = "/processed/" + id + "?t=" + t;
        }
    </script>
</head>

<body>

<h2>HTTP-Based Multi-Camera Interface</h2>

<div class="grid">

    <!-- CAMERA 1 -->
    <div class="panel">
        <h3>Camera 1</h3>

        <input id="url1" placeholder="Enter camera URL (e.g. /video_feed)">
        <button onclick="startCamera(1)">Connect</button>

        <div class="live">
            <h4>Live</h4>
            <img id="live1">
        </div>

        <button onclick="capture(1)">Capture</button>
        <button onclick="processImage(1)">Process</button>

        <div class="bottom">
            <div class="block">
                <h4>Captured</h4>
                <img id="raw1">
            </div>
            <div class="block">
                <h4>Processed</h4>
                <img id="proc1">
            </div>
        </div>
    </div>

    <!-- CAMERA 2 (READY FOR IPHONE) -->
    <div class="panel">
        <h3>Camera 2</h3>

        <input placeholder="Enter camera URL">
        <button disabled>Connect</button>

        <div class="live">
            <h4>Live</h4>
            <img>
        </div>

        <div class="bottom">
            <div class="block">
                <h4>Captured</h4>
                <img>
            </div>
            <div class="block">
                <h4>Processed</h4>
                <img>
            </div>
        </div>
    </div>

</div>

</body>
</html>
""")


# ================= MAIN =================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
