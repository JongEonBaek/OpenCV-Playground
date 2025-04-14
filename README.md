# AR Chessboard Pyramid

이 프로젝트는 OpenCV를 활용하여 비디오에 등장하는 체스보드 패턴을 인식하고, 그 위치 정보를 기반으로 3D 삼각뿔(Pyramid)을 증강현실(AR)로 시각화하는 간단한 데모입니다.

---

## 🔧 주요 기능

- 비디오에서 체스보드 패턴(8x6 내부 코너)을 인식
- `cv2.solvePnP`를 이용해 카메라의 위치와 자세(Pose) 추정
- 체스보드 위에 3D 삼각뿔을 렌더링하여 AR 효과 구현
- 스페이스바로 일시정지/재생, `s` 키로 프레임 저장 기능 포함

---

## ▶️ 데모 결과

![pyramid_result](https://github.com/user-attachments/assets/e3356e34-cda6-4943-9656-0a27bb54c17c)

> 체스보드를 인식하고 그 위에 삼각뿔을 AR로 시각화한 이미지

---

🐍 파이썬 코드 설명 (Python Code Description)
이 섹션에서는 주요 파이썬 코드 블록을 설명합니다.

📌 1. 카메라 내부 파라미터 (Camera Intrinsic Parameters)
K = np.array([
    [375.80862274, 0, 189.74191902],
    [0, 373.46722139, 216.74330588],
    [0, 0, 1]
])
dist_coeff = np.array([-0.35423594, 0.14330272, 0.01454548, -0.00846743, -0.04192887])

- K: 카메라의 내부 행렬로 초점 거리와 광학 중심 정보를 담고 있습니다.
- dist_coeff: 카메라 렌즈 왜곡 계수

📌 2. 체스보드 좌표 설정 (3D Chessboard Grid)
board_pattern = (8, 6)  # 체스보드 내부 코너 수 (cols, rows)
board_cellsize = 0.024  # 셀 하나의 실제 크기 (단위: m)

obj_points = board_cellsize * np.array(
    [[c, r, 0] for r in range(board_pattern[1]) for c in range(board_pattern[0])],
    dtype=np.float32
)

- 체스보드 평면상의 3D 좌표 생성 (Z=0)
- solvePnP()에서 실제 공간상의 점으로 사용됨

📌 3. 삼각뿔 3D 모델 정의 (Pyramid Geometry)
base = board_cellsize
height = board_cellsize * 1.2
pyramid_3d = np.array([
    [0, 0, 0], [base, 0, 0], [base, base, 0], [0, base, 0],  # 밑면 4점
    [base / 2, base / 2, -height]                            # 꼭짓점 (윗점)
], dtype=np.float32)

offset = board_cellsize * np.array([4, 2, 0])
pyramid_3d += offset

- 3D 삼각뿔을 구성하는 5개의 점을 정의
- 체스보드의 (col=4, row=2) 위치를 기준으로 피라미드가 올라가게 오프셋 적용

📌 4. 체스보드 코너 인식 및 카메라 자세 추정
complete, corners = cv.findChessboardCorners(gray, board_pattern, None)

if complete:
    img_points = cv.cornerSubPix(gray, corners, (11, 11), (-1, -1), board_criteria)
    ret, rvec, tvec = cv.solvePnP(obj_points, img_points, K, dist_coeff)
    
- 영상에서 체스보드를 인식하고 코너 좌표 추출
- cv.solvePnP()를 통해 카메라의 회전(rvec)과 이동(tvec) 벡터를 추정 → 카메라 pose 계산

📌 5. 삼각뿔 투영 및 시각화
projected, _ = cv.projectPoints(pyramid_3d, rvec, tvec, K, dist_coeff)
projected = np.int32(projected).reshape(-1, 2)

cv.polylines(img, [projected[:4]], isClosed=True, color=(0, 255, 0), thickness=2)
for i in range(4):
    cv.line(img, tuple(projected[i]), tuple(projected[4]), (0, 0, 255), 2)

- 3D 좌표를 2D 이미지 상으로 투영
- 삼각뿔의 밑면은 초록색, 꼭짓점은 빨간 선으로 연결

📌 6. 카메라의 월드 좌표 계산
R, _ = cv.Rodrigues(rvec)
p = (-R.T @ tvec).flatten()
info = f'XYZ: [{p[0]:.3f} {p[1]:.3f} {p[2]:.3f}]'
cv.putText(img, info, (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

- 카메라 위치를 월드 좌표계 기준으로 변환 (world → camera 반전)
- 좌상단에 XYZ 포맷으로 출력

📌 7. 키보드 이벤트 처리
key = cv.waitKey(30)

if key == ord('s'):
    cv.imwrite("pyramid_result.png", img)
elif key == 27:
    break
elif key == 32:
    paused = not paused

- s	: 현재 화면 저장
- ESC	: 프로그램 종료
- Space	: 일시정지 / 재생 전환
