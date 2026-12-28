import cv2
source = cv2.VideoCapture('ci-tutorial-720.mp4')
fps = source.get(cv2.CAP_PROP_FPS)
width = int(source.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(source.get(cv2.CAP_PROP_FRAME_HEIGHT))
out = cv2.VideoWriter('ci-tutorial-timestamped.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
assert out.isOpened()
frame_number = 0
while True:
    ok, frame = source.read()
    if not ok:
        break
    caption = f'ADB command 2026-12-29 04:24:51.651 +07:00  |  video +{frame_number / fps:06.3f}s'
    cv2.rectangle(frame, (5, 5), (760, 42), (0, 0, 0), -1)
    cv2.putText(frame, caption, (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.63, (255, 255, 255), 1, cv2.LINE_AA)
    out.write(frame)
    frame_number += 1
out.release()
source.release()
video = cv2.VideoCapture('ci-tutorial-timestamped.mp4')
assert video.read()[0] and int(video.get(cv2.CAP_PROP_FRAME_COUNT)) == frame_number
print(frame_number, fps)
