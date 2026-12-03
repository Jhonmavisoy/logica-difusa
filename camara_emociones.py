import cv2
import mediapipe as mp
from deepface import DeepFace

# ==========================
# MAPEO EMOCIÓN → ESTADO
# ==========================
def interpretar_estado(emocion):
    mapa = {
        "happy": "Motivado 😊",
        "neutral": "Concentrado 📖",
        "sad": "Cansado 😴",
        "angry": "Frustrado 😠",
        "fear": "Estresado 😰",
        "surprise": "Confundido 😲",
        "disgust": "Desinteresado 😒"
    }
    return mapa.get(emocion, "Desconocido")

# ==========================
# MEDIAPIPE FACE DETECTION
# ==========================
mp_face = mp.solutions.face_detection
face_detection = mp_face.FaceDetection(min_detection_confidence=0.5)

# ==========================
# CÁMARA
# ==========================
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("🚀 Sistema IA local iniciado (sin API)")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_detection.process(rgb)

    if results.detections:
        for detection in results.detections:

            bbox = detection.location_data.relative_bounding_box
            h, w, _ = frame.shape

            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            ancho = int(bbox.width * w)
            alto = int(bbox.height * h)

            # Recortar rostro
            face_img = frame[y:y+alto, x:x+ancho]

            try:
                # Analizar emoción
                analisis = DeepFace.analyze(
                    face_img,
                    actions=['emotion'],
                    enforce_detection=False
                )

                emocion = analisis[0]['dominant_emotion']
                estado = interpretar_estado(emocion)

            except:
                estado = "Analizando..."

            # Dibujar rectángulo
            cv2.rectangle(frame, (x, y), (x+ancho, y+alto), (0, 255, 0), 2)

            # Texto encima
            cv2.putText(
                frame,
                estado,
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

    cv2.imshow("Sistema Inteligente SIN API", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()