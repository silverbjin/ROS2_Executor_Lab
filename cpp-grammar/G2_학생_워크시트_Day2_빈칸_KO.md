# Day 2 빈칸 워크시트 — 람다 캡처·생성·초기화 목록 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 빈칸을 채워라. 캡처를 빼면 어떤 오류가 나는지 예측하라.

## 코드 발췌 (원본 위치 표기)
// 초기화 목록은 왜 본문보다 먼저인가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:28-30
```cpp
  /*빈칸: 암시 변환 차단*/ StreamSub(const Args & args)
  : Node("stream_sub"), args_(args)
  {
```

// /*빈칸: 공유 소유 생성*/는 무엇을 만드는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:83-83
```cpp
  auto node = std::/*빈칸: 공유 소유 생성*/<StreamSub>(args);
```

// 람다 캡처 /*빈칸: this 캡처*/는 왜 필요한가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:33-35
```cpp
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos),
      /*빈칸: this 캡처*/(const std_msgs::msg::String & msg) { on_msg(msg); });
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
