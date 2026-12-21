// =====================================================================
// CH16 심화 C++판 — regression_judge.cpp (재생 회귀 판정 LAB-A2)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_record/ch16_adv_record/regression_judge.py
// 수신 건수가 기준 미만이면 FAIL로 종료 코드 1.
// [비교] Python argparse 대신 argv를 직접 파싱한다. ROS 노드가 아닌
// 일반 CLI 프로그램이라 rclcpp를 쓰지 않는다.
// =====================================================================
#include <cstdio>
#include <cstdlib>  // std::atoi
#include <cstring>  // std::strcmp

int main(int argc, char* argv[]) {
  int received = -1;
  int min_count = 10;
  // [문법] argv는 C 문자열(char*) 배열이다. std::strcmp로 비교한다.
  for (int i = 1; i + 1 < argc; i += 2) {
    if (std::strcmp(argv[i], "--received") == 0) {
      received = std::atoi(argv[i + 1]);
    } else if (std::strcmp(argv[i], "--min-count") == 0) {
      min_count = std::atoi(argv[i + 1]);
    }
  }
  if (received < 0) {
    std::fprintf(stderr, "usage: regression_judge --received N [--min-count M]\n");
    return 2;
  }
  const bool ok = received >= min_count;
  std::printf("REGRESSION %s received=%d min=%d\n", ok ? "PASS" : "FAIL",
              received, min_count);
  return ok ? 0 : 1;  // Python sys.exit(0 if ok else 1) 대응.
}
