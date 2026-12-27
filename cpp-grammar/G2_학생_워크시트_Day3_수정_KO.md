# Day 3 수정 워크시트 — QoS·파라미터 수정과 gtest 실패 해석 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. QoS 값 또는 파라미터 기본값을 바꿔 결과 변화를 기록하라.
2. gtest 1개를 일부러 실패시켜 메시지를 해석하고 원복하라.

## 코드 발췌 (원본 위치 표기)
// QoS 객체는 어떻게 조립되는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:33-34
```cpp
    sub_ = create_subscription<std_msgs::msg::String>(
      args_.topic, ch13_adv_profile::make_qos(args_.qos),
```

// 파라미터 선언은 어떻게 읽는가? — docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:25-27
```cpp
    // declare_parameter<T>: Python declare_parameter와 같지만 타입을
    // 템플릿 인자(<std::string>)로 명시한다. 반환값이 곧 파라미터 값이다.
    prefix_ = declare_parameter<std::string>("message_prefix", "hello");
```

// 예측해 보라: 이 테스트가 실패하면? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/test/test_rules.cpp:26-28
```cpp
TEST(ProfileRules, DefaultTableViolations)
{
  auto violations =
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
