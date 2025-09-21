import cv2 as cv
import numpy as np

# === 카메라 내부 파라미터 ===
K = np.array([
    [375.80862274, 0, 189.74191902],
    [0, 373.46722139, 216.74330588],
    [0, 0, 1]
])
dist_coeff = np.array([-0.35423594, 0.14330272, 0.01454548, -0.00846743, -0.04192887])

# === 체스보드 패턴 설정 ===
board_pattern = (8, 6)  # (cols, rows): 내부 코너 수
board_cellsize = 0.024  # 24mm

# === 체스보드 평면상의 3D 좌표 생성 ===
obj_points = board_cellsize * np.array(
    [[c, r, 0] for r in range(board_pattern[1]) for c in range(board_pattern[0])],
    dtype=np.float32
)

# === 삼각뿔의 3D 좌표 정의 ===
# 밑면: 4개 꼭짓점, 꼭짓점(윗점) 1개 총 5개
base = board_cellsize
height = board_cellsize * 1.2
pyramid_3d = np.array([
    [0, 0, 0], [base, 0, 0], [base, base, 0], [0, base, 0],  # 밑면 4점
    [base / 2, base / 2, -height]                            # 윗점 (꼭짓점)
], dtype=np.float32)

# 체스보드 위의 위치로 이동 (예: (col=4, row=2) 부근)
offset = board_cellsize * np.array([4, 2, 0])
pyramid_3d += offset

# === 비디오 열기 ===
video_file = 'recorded_video.avi'  # 🔁 비디오 경로
video = cv.VideoCapture(video_file)

# === 코너 정제 기준 ===
board_criteria = (
    cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

# === 일시정지 변수 ===
paused = False

while True:
    if not paused:
        valid, img = video.read()
        if not valid:
            print("Video ended or can't read frame.")
            break

        gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
        complete, corners = cv.findChessboardCorners(gray, board_pattern, None)

        if complete:
            img_points = cv.cornerSubPix(gray, corners, (11, 11), (-1, -1), board_criteria)
            ret, rvec, tvec = cv.solvePnP(obj_points, img_points, K, dist_coeff)

            # 삼각뿔 투영
            projected, _ = cv.projectPoints(pyramid_3d, rvec, tvec, K, dist_coeff)
            projected = np.int32(projected).reshape(-1, 2)

            # 밑면 그리기
            cv.polylines(img, [projected[:4]], isClosed=True, color=(0, 255, 0), thickness=2)

            # 윗점 연결
            for i in range(4):
                cv.line(img, tuple(projected[i]), tuple(projected[4]), (0, 0, 255), 2)

            # 카메라 위치 출력
            R, _ = cv.Rodrigues(rvec)
            p = (-R.T @ tvec).flatten()
            info = f'XYZ: [{p[0]:.3f} {p[1]:.3f} {p[2]:.3f}]'
            cv.putText(img, info, (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # 이미지 출력
    if 'img' in locals():
        cv.imshow("AR Pyramid Pose", img)

    key = cv.waitKey(30)

    if key == ord('s'):
        cv.imwrite("pyramid_result.png", img)
        print("Saved as pyramid_result.png")
    elif key == 27:  # ESC
        break
    elif key == 32:  # Spacebar toggle pause
        paused = not paused
        print("Paused" if paused else "Resumed")

video.release()
cv.destroyAllWindows()
