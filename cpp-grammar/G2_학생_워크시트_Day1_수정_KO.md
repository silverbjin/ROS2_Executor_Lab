# Day 1 수정 워크시트 — 상수·기본값 수정 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. constexpr/기본값 1곳을 바꿔 빌드하고 출력 변화를 기록하라.
2. 원래 값으로 되돌렸는지 확인하라.

## 코드 발췌 (원본 위치 표기)
// const는 위치마다 무엇이 다른가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:50-53
```cpp

  bool finished(double now) const
  {
    return done_at_ > 0.0 && now - done_at_ >= args_.hold_sec;
```

// 컨테이너는 Python과 어떻게 대응하는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:38-39
```cpp
  std::vector<long long> seqs;
  std::vector<double> ages;
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
