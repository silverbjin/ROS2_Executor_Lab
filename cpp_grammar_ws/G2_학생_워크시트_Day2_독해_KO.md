# Day 2 독해 워크시트 — 소유권·수명 흐름 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 소유자(unique/shared 멤버)를 찾고 수명 흐름을 그려라.
2. [this] 캡처가 왜 필요한지 적어라.

## 코드 발췌 (원본 위치 표기)
// 왜 멤버에 보관하는가? — docs/ch14/CPP/R01/ch14_cpp_ws/src/ch14_basic/src/tree_broadcaster.cpp:92-95
```cpp
  std::unique_ptr<tf2_ros::StaticTransformBroadcaster> static_br_;
  std::unique_ptr<tf2_ros::TransformBroadcaster> br_;
  rclcpp::TimerBase::SharedPtr timer_;  // SharedPtr = 공유 소유 스마트 포인터
};
```

// 람다 캡처 [this]는 왜 필요한가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:33-35
```cpp
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos),
      [this](const std_msgs::msg::String & msg) { on_msg(msg); });
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
