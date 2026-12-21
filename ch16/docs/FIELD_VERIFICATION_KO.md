# CH16 현장 검증 시트 (GUI 화면 확인 분리)

RViz2·rqt 화면 표시는 자동 판정과 섞지 않고 이 시트에 따로
기록합니다. GUI가 없는 환경에서는 NOT_RUN으로 남깁니다.
실패 기록도 지우지 않습니다.

```text
이름 / 조 / 날짜:
환경: Ubuntu 24.04 / ROS 2 Jazzy / ROS_DOMAIN_ID:
워크스페이스 ZIP SHA256(강사가 알려준 값과 대조):

[ ] RViz2에서 마커가 표시되는가 (Fixed Frame 확인)
    설정 파일: src/ch16_basic/config/ch16.rviz
    관찰 결과:
[ ] RViz2에서 TF 축(map→base_link→lidar_link)이 표시되는가
    관찰 결과:
[ ] rqt_graph 연결 그림이 topic list와 일치하는가
    관찰 결과:
[ ] rqt_plot 수치 곡선이 hz 측정과 같은 경향인가
    관찰 결과:
[ ] rqt_console에서 레벨 필터가 동작하는가
    관찰 결과:

판정(PASS/FAIL/HOLD/NOT_RUN):
화면이 안 보일 때 확인한 순서(scale·alpha·Fixed Frame·QoS·lifetime):
남은 가설과 미해결 항목:
```
