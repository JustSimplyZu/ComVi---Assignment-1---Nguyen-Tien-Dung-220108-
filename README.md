# Camera Capture and Image Processing System

This repository contains a camera-based image capture and processing system implemented in Python using OpenCV and Flask. The project includes a web-based camera interface required for Assignment 1, as well as additional local testing scripts.

---

## Repository Structure

├── camera_server.py # Flask web server (REQUIRED for Assignment 1)
├── main.py # Local camera capture and processing
├── process.py # Image processing functions
└── pycache/ # Auto-generated Python cache files


---

## File Description

### camera_server.py (Required for Assignment 1)
This is the main file required to run Assignment 1.

- Launches a Flask-based web application
- Streams live video from the system camera using HTTP (MJPEG)
- Allows image capture and image processing through the browser
- Displays live, captured, and processed images in real time

This file demonstrates the complete workflow: camera acquisition, image processing, and web visualization.

---

### main.py
Runs the camera locally without a web interface.

- Captures video directly from the local camera
- Applies image processing using OpenCV
- Used primarily for testing and development

---

### process.py
Contains the image processing logic used by the local camera pipeline.

- Converts images to grayscale
- Applies basic filtering operations
- Designed to be modular and easy to extend

---

### __pycache__/
Automatically generated Python cache files created during execution.  
These files are not required to run the project.

---

### Notes
- Only camera_server.py is required for Assignment 1
- main.py and process.py are included for local testing and reference
- The project uses OpenCV for image acquisition and Flask for web streaming

