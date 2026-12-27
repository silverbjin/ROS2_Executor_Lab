# Day 1 빈칸 워크시트 — 기초 표기 빈칸 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 빈칸을 채우고 각 선택 이유를 적어라.

## 코드 발췌 (원본 위치 표기)
// /*빈칸: 타입 추론*/는 타입을 생략한 것인가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:42-45
```cpp
  void on_msg(/*빈칸: 수정 금지*/ std_msgs/*빈칸: 소속*/msg/*빈칸: 소속*/String & msg)
  {
    /*빈칸: 타입 추론*/ payload = ch13_adv_profile/*빈칸: 소속*/parse_payload(msg.data);
    if (payload.seq) {  // optional 검사 = Python seq is not None
```

// /*빈칸: 수정 금지*/는 위치마다 무엇이 다른가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:50-53
```cpp

  bool finished(double now) /*빈칸: 수정 금지*/
  {
    return done_at_ > 0.0 && now - done_at_ >= args_.hold_sec;
```

// 값·참조·포인터는 어떻게 다른가? — docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:28-31
```cpp
    /*빈칸: 수정 금지*/ double period = declare_parameter<double>("period_sec", 0.5);
    // [문법] 템플릿 함수 create_publisher<메시지타입>: Python은 타입 객체를
    //        인자로 넘기지만(create_publisher(String, ...)), C++은 <...>로 준다.
    pub_ = create_publisher<std_msgs/*빈칸: 소속*/msg/*빈칸: 소속*/String>("chatter", 10);
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
