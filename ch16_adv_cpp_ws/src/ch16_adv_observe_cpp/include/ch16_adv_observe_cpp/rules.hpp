// =====================================================================
// CH16 심화 C++판 — rules.hpp (ROS 독립 판정 로직 선언)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/rules.py
// LAB-A1/A2/A4/A6/A8 판정 로직. 단위 테스트(gtest) 대상이다.
// =====================================================================
#pragma once

#include <array>
#include <map>
#include <string>
#include <variant>
#include <vector>

namespace ch16_adv_observe_cpp {

// [문법] constexpr: 컴파일 시점에 확정되는 상수. Python 모듈 상수
// REPRO_REQUIRED 튜플 대응. std::array는 크기 고정 배열이다.
inline constexpr std::array<const char*, 6> kReproRequired = {
    "symptom", "condition", "input", "expected", "actual",
    "removed_variables"};

// [문법] std::variant<A, B>: A 또는 B 중 하나를 담는 타입.
// Python dict 값이 str일 수도 list일 수도 있는 동적 타입을, C++에서는
// variant로 명시한다. std::map은 Python dict 대응(키 정렬 보장).
using SpecValue = std::variant<std::string, std::vector<std::string>>;
using ReproSpec = std::map<std::string, SpecValue>;

// 재현 명세에서 빠진 항목 목록을 돌려준다. 빈 목록이면 완성.
std::vector<std::string> validate_repro_spec(const ReproSpec& spec);

bool regression_verdict(int received, int min_count);

// 로그 정책 판정: 정보 로그율 상한 + ERROR 이벤트 누락 0.
// seconds<=0이면 std::invalid_argument(Python ValueError 대응).
bool log_policy_ok(int info_lines, double seconds, double max_rate,
                   bool error_present);

// [문법] struct: 필드 묶음. Python dict {"count":..., "mean":...} 대신
// 이름 있는 필드로 반환해 타입 안전성을 얻는다.
struct JitterStats {
  std::size_t count;
  double mean;
  double max;
  double stdev;
};

// 수신 간격 분포 요약. 평균만 보지 않고 최대·표준편차를 함께 본다.
JitterStats jitter_stats(const std::vector<double>& intervals);

// 최대 간격이 공칭 주기의 factor배를 넘으면 타이밍 이상으로 판정.
bool timing_anomaly(const std::vector<double>& intervals,
                    double nominal_period, double factor = 3.0);

// 본편 정지거리 공식. 경계: v=0 -> 0, 음수 속도·decel<=0·비유한 -> 오류.
double compute_stop_distance(double v, double decel);

}  // namespace ch16_adv_observe_cpp
