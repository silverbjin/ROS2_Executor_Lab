# Day 3 빈칸 워크시트 — 종합 빈칸 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. Day1~3 문법이 섞인 빈칸을 치트시트를 보며 채워라.

## 코드 발췌 (원본 위치 표기)
// /*빈칸: 부모 가상함수 재정의*/ 콜백은 어떻게 읽는가? — docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/lifecycle_talker.cpp:36-38
```cpp
  //        /*빈칸: 부모 가상함수 재정의*/를 붙이면 컴파일러가 불일치를 잡아 준다.
  CallbackReturn on_configure(const State & /*state*/) /*빈칸: 부모 가상함수 재정의*/
  {
```

// gtest 코드는 어떻게 읽는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/test/test_rules.cpp:19-23
```cpp
TEST(ProfileRules, DesignedTablePasses)
{
  /*빈칸: gtest 검증 매크로 접두*/TRUE(
    ch13_adv_profile::check_design(
      ch13_adv_profile::designed_table()).empty());
```

// 소멸자와 RAII는 무엇인가? — docs/ch16/CPP/R01/ch16_cpp_ws/src/ch16_basic_cpp/src/listener.cpp:27-27
```cpp
  ~Listener() /*빈칸: 부모 가상함수 재정의*/ {
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
