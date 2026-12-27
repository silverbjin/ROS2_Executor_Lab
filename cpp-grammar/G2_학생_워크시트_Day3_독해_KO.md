# Day 3 독해 워크시트 — 실전 독해(처음 보는 파일) (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 무엇을 구독/발행하고 어떤 콜백이 언제 불리는지 정리하라.
2. main 패턴(init→make_shared→spin→shutdown)을 표시하라.

## 코드 발췌 (원본 위치 표기)
// main 패턴은 어떤 순서인가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:83-83
```cpp
  auto node = std::make_shared<StreamSub>(args);
```

// 발행·구독·타이머 생성 패턴은? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:39-42
```cpp
    pub_ = create_publisher<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos));
    // 발견·매칭이 끝난 뒤 발행 시작 (컨테이너 발견 지연 실측 대응)
    start_at_ = ch13_adv_profile::epoch_now() + args_.warmup_sec;
```

// 파라미터 선언은 어떻게 읽는가? — docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:25-27
```cpp
    // declare_parameter<T>: Python declare_parameter와 같지만 타입을
    // 템플릿 인자(<std::string>)로 명시한다. 반환값이 곧 파라미터 값이다.
    prefix_ = declare_parameter<std::string>("message_prefix", "hello");
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
