import cv2
import mediapipe as mp
import serial

def map_value(val, in_min, in_max, out_min, out_max):
    if (val < in_min):
        val = in_min
    if (val > in_max):
        val = in_max
    return (val - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;

def main():
    # access webcam
    cap = cv2.VideoCapture(0)
    
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils

    x_smooth, y_smooth = 0,0
    alpha = 0.7

    baudrate = 9600
    port = "COM16"

    with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.6, min_tracking_confidence=0.6) as hands:
        # print("1 : ak mw manual input || 2 : pake opencv bg || 0 : ak mw keluar ajh")
        # user_input = input("Masukkan pilihan : ")
        while True:
            print("1 : ak mw manual input || 2 : pake opencv bg || 0 : ak mw keluar ajh")
            user_input = input("Masukkan pilihan : ")
            

            if user_input == '0':
                break

            elif user_input == '1':
                while(True):
                    servox_input = int(input("Servo x : "))
                    servox_mapped = int(map_value(servox_input, -150, 150, 0, 640))
                    servox_speed_raw = int(input("Servo x speed : "))
                    servox_speed = int(map_value(servox_speed_raw, 0, 85, 0, 1023))
                    
                    servoy_input = int(input("Servo y : "))
                    servoy_mapped = int(map_value(servoy_input, -150, 150, 0, 480))
                    servoy_speed_raw = int(input("Servo x speed : "))
                    servoy_speed = int(map_value(servoy_speed_raw, 0, 85, 0, 1023))
                    
                    msg = f"{servox_mapped},{servoy_mapped},{servox_speed},{servoy_speed}\n"
                    print(msg)
                    with serial.serial_for_url(port, baudrate) as ser:
                        ser.write(msg.encode())
                    print("Data Terkirim!\n")
                    print("Kembali ?")
                    choice = input("[y/n] : ")
                    if choice == 'y' or choice == 'Y':
                        break

            elif (user_input) == '2':
                cap = cv2.VideoCapture(0)
                while(True):
                    ret, frame = cap.read()
                    if not ret:
                        break
                    frame = cv2.flip(frame, 1)
                    

                    h, w, _ = frame.shape
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    results = hands.process(rgb)

                    if results.multi_hand_landmarks:
                        handLms = results.multi_hand_landmarks[0]
                        lm = handLms.landmark[8]

                        x_norm, y_norm = lm.x, lm.y
                        x_px = int(x_norm * w)
                        y_px = int(y_norm * h)

                        cv2.circle(frame, (x_px, y_px), 8, (0,255,0), -1)
                        cv2.putText(frame, f"Index: {x_px},{y_px}", (x_px+10, y_px-10),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
                    
                        mp_drawing.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

                        msg = f"{x_px},{y_px},{1023}.{1023}\n"
                        print(msg)
                        with serial.serial_for_url(port, baudrate) as ser:
                            ser.write(msg.encode())

                    cv2.imshow('frame',frame)
                    if cv2.waitKey(1) == ord('q'):
                        break

                # release everything
                cap.release()
                cv2.destroyAllWindows()
            # elif (user_input) == '3':
                


if __name__ == "__main__":
    main()