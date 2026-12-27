# Day 2 수정 워크시트 — 람다↔bind 전환 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 타이머/구독 콜백을 람다와 bind 방식으로 바꿔 동작 동일성을 확인하라.

## 코드 발췌 (원본 위치 표기)
// 캡처 방식은 어떻게 구분하는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:46-48
```cpp
    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / args_.rate),
      [this]() { on_timer(); });
```

// bind와 function은 람다와 무엇이 다른가? — docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/listener.cpp:22-24
```cpp
    // [문법] std::bind(&Listener::cb, this, std::placeholders::_1):
    //        멤버 함수를 콜백으로 묶는다. Python 바운드 메서드 self.cb에 대응.
    //        _1은 "호출 때 첫 인자(메시지)를 여기에 넣어라"는 자리 표시다.
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
