import cv2
import mediapipe as mp
import serial
import time

# conectar arduino
arduino = serial.Serial('COM8',9600)
time.sleep(2)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

tipIds = [4,8,12,16,20]

while True:

    ret, frame = cap.read()
    frame = cv2.flip(frame,1)

    imgRGB = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    dedos = []

    if results.multi_hand_landmarks:

        for handLms in results.multi_hand_landmarks:

            lmList = []

            for id,lm in enumerate(handLms.landmark):

                h,w,c = frame.shape
                cx,cy = int(lm.x*w), int(lm.y*h)

                lmList.append((cx,cy))

            # pulgar
            if lmList[tipIds[0]][0] > lmList[tipIds[0]-1][0]:
                dedos.append(1)
            else:
                dedos.append(0)

            # otros dedos
            for id in range(1,5):

                if lmList[tipIds[id]][1] < lmList[tipIds[id]-2][1]:
                    dedos.append(1)
                else:
                    dedos.append(0)

            total = dedos.count(1)

            # enviar a arduino
            arduino.write((str(total)+"\n").encode())

            cv2.putText(frame,str(total),(50,100),
            cv2.FONT_HERSHEY_SIMPLEX,3,(0,255,0),3)

            mp_draw.draw_landmarks(frame,handLms,mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Detector de dedos",frame)

    if cv2.waitKey(1)==27:
        break

cap.release()
cv2.destroyAllWindows()