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

