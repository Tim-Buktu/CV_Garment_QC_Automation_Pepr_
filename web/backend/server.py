from flask import Flask, request, jsonify, send_from_directory
import cv2, cv2.aruco as aruco, os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MARKER_REAL_LENGTH_CM = 10.0

@app.route('/detect_marker', methods=['POST'])
def detect_marker():
    file = request.files.get('image')
    if not file:
        return jsonify({'error':'No image'}),400
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    img = cv2.imread(path)
    ar_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
    det = aruco.ArucoDetector(ar_dict, aruco.DetectorParameters())
    corners, ids, _ = det.detectMarkers(img)
    if ids is None:
        return jsonify({'error':'No marker'}),200

    pts = corners[0].reshape((4,2)).tolist()
    def d(a,b): return ((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
    px = (d(pts[0],pts[1])+d(pts[1],pts[2]))/2
    return jsonify({'px_per_cm': px/MARKER_REAL_LENGTH_CM, 'corners': pts})

if __name__=='__main__':
    app.run(debug=True)
