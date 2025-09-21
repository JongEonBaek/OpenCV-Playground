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

## 🐍 파이썬 코드 설명 (Python Code Description)

```python
# 내부 카메라 행렬 (Intrinsic Matrix)
K = np.array([
    [375.80862274, 0, 189.74191902],    # fx, 0, cx
    [0, 373.46722139, 216.74330588],    # 0, fy, cy
    [0, 0, 1]                           # 상수 행
])

# 왜곡 계수 (Distortion Coefficients): [k1, k2, p1, p2, k3]
dist_coeff = np.array([-0.35423594, 0.14330272, 0.01454548, -0.00846743, -0.04192887])

# 체스보드의 패턴 (가로 8, 세로 6의 내부 코너)
board_pattern = (8, 6)

# 체스보드 한 칸의 실제 크기 (단위: meter)
board_cellsize = 0.024

# 체스보드의 3D 좌표를 생성 (z = 0 인 평면 상의 점들)
obj_points = board_cellsize * np.array(
    [[c, r, 0] for r in range(board_pattern[1]) for c in range(board_pattern[0])],
    dtype=np.float32
)

# 피라미드의 밑면 한 변 길이 및 높이 설정
base = board_cellsize
height = board_cellsize * 1.2

# 피라미드 3D 점 정의 (밑면 4개 점 + 꼭짓점)
pyramid_3d = np.array([
    [0, 0, 0], [base, 0, 0], [base, base, 0], [0, base, 0],         # 밑면 네 꼭짓점
    [base / 2, base / 2, -height]                                  # 위 꼭짓점 (z 축 위로 솟아 있음)
], dtype=np.float32)

# 피라미드를 체스보드의 중앙으로 이동
offset = board_cellsize * np.array([4, 2, 0])  # 체스보드 중앙에 위치하도록 x=4, y=2만큼 이동
pyramid_3d += offset

# 체스보드 코너 인식 시도
complete, corners = cv.findChessboardCorners(gray, board_pattern, None)

if complete:
    # 코너 좌표를 더 정밀하게 보정
    img_points = cv.cornerSubPix(gray, corners, (11, 11), (-1, -1), board_criteria)

    # 3D-2D 대응점을 통해 카메라 pose 추정 (회전, 이동 벡터)
    ret, rvec, tvec = cv.solvePnP(obj_points, img_points, K, dist_coeff)

    # 3D 피라미드를 이미지 상으로 투영
    projected, _ = cv.projectPoints(pyramid_3d, rvec, tvec, K, dist_coeff)
    projected = np.int32(projected).reshape(-1, 2)  # 정수 픽셀 좌표로 변환

    # 피라미드 밑면 사각형 그리기 (녹색)
    cv.polylines(img, [projected[:4]], isClosed=True, color=(0, 255, 0), thickness=2)

    # 각 밑면 꼭짓점에서 꼭대기점으로 선 그리기 (빨간색)
    for i in range(4):
        cv.line(img, tuple(projected[i]), tuple(projected[4]), (0, 0, 255), 2)

    # 카메라 위치 계산 (월드 좌표계 기준): p = -R^T * t
    R, _ = cv.Rodrigues(rvec)
    p = (-R.T @ tvec).flatten()

    # 카메라의 위치 정보를 이미지에 출력
    info = f'XYZ: [{p[0]:.3f} {p[1]:.3f} {p[2]:.3f}]'
    cv.putText(img, info, (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

# 키보드 입력 받기
key = cv.waitKey(30)

if key == ord('s'):
    # 's' 키를 누르면 이미지 저장
    cv.imwrite("pyramid_result.png", img)
elif key == 27:
    # ESC 키를 누르면 루프 종료 (보통 while 루프 안에서 사용)
    break
elif key == 32:
    # 스페이스바를 누르면 일시정지/재개 toggle
    paused = not paused
    print("Paused" if paused else "Resumed")

video.release()
cv.destroyAllWindows()    

