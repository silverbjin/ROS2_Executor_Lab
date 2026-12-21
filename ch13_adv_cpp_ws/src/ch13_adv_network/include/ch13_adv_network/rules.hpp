// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/ch13_adv_network/rules.py
// 손실·지연 주입과 RMW 설정 규칙 (ROS 독립).
//
// Python판은 xml.etree로 XML을 파싱했지만, C++ 표준 라이브러리에는
// XML 파서가 없어 정규식(std::regex)으로 루트 태그와 xmlns를 뽑는다.
// 설정 파일이 파싱 가능한지 확인하는 목적에는 충분하지만, 본격 XML
// 처리는 tinyxml2 같은 라이브러리를 쓴다.
#pragma once

#include <cstdint>
#include <fstream>
#include <regex>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

namespace ch13_adv_network {

// RMW 구현 -> 벤더 설정 파일을 가리키는 환경변수.
// Python RMW_CONFIG_ENV dict 대응. 출력 순서를 Python판과 맞추려고
// std::map(키 정렬) 대신 순서 있는 vector를 쓴다.
inline const std::vector<std::pair<std::string, std::string>> &
rmw_config_env()
{
  static const std::vector<std::pair<std::string, std::string>> kEnv{
    {"rmw_fastrtps_cpp", "FASTDDS_DEFAULT_PROFILES_FILE"},
    {"rmw_cyclonedds_cpp", "CYCLONEDDS_URI"},
  };
  return kEnv;
}

// 결정적 손실 패턴: 같은 seq는 항상 같은 판정 (CI 재현성).
// Python deterministic_drop() 대응.
// [문법] Python int는 크기 제한이 없지만 C++ 정수 타입은 폭이 고정돼
// 있다. seq * 2654435761 이 32비트를 넘으므로 64비트(uint64_t)로
// 계산해야 Python판과 같은 판정이 나온다. ULL 접미사는 64비트 상수 표시.
inline bool deterministic_drop(long long seq, int drop_pct)
{
  if (drop_pct <= 0) {
    return false;
  }
  if (drop_pct >= 100) {
    return true;
  }
  std::uint64_t hashed =
    (static_cast<std::uint64_t>(seq) * 2654435761ULL) >> 8;
  return static_cast<int>(hashed % 100) < drop_pct;
}

// Python expected_received() 대응. retry면 재전송으로 전부 도착한다고 본다.
inline long long expected_received(
  long long sent, int drop_pct, bool retry = false)
{
  if (retry) {
    return sent;
  }
  long long received = 0;
  for (long long seq = 1; seq <= sent; ++seq) {
    if (!deterministic_drop(seq, drop_pct)) {
      ++received;
    }
  }
  return received;
}

// 벤더 설정 XML이 파싱 가능한지 검사한다. Python check_xml_config() 대응.
// 반환값은 (ok, root_tag) 쌍이다. Python xml.etree의 root.tag는
// 네임스페이스가 있으면 "{네임스페이스URI}태그" 형식이므로, 출력 계약을
// 맞추려고 xmlns 속성을 읽어 같은 형식으로 조립한다.
inline std::pair<bool, std::string> check_xml_config(const std::string & path)
{
  std::ifstream input(path);
  if (!input) {
    // Python판은 예외 문자열을 돌려줬다. C++판은 열 수 없는 경로를 알린다.
    return {false, "cannot open: " + path};
  }
  std::stringstream buffer;
  buffer << input.rdbuf();  // 파일 전체 읽기. Python read_text() 대응
  std::string text = buffer.str();

  // XML 선언(<?xml ...?>)과 주석(<!-- ... -->)을 건너뛰고 첫 요소 태그를 찾는다.
  // [문법] raw string R"(...)"는 백슬래시를 이스케이프 없이 쓰는 표기다.
  // Python r"..." 원시 문자열과 같은 역할이다.
  std::string stripped = std::regex_replace(
    text, std::regex(R"RE(<!--[\s\S]*?-->)RE"), "");
  stripped = std::regex_replace(
    stripped, std::regex(R"RE(<\?[\s\S]*?\?>)RE"), "");
  std::regex root_re(R"RE(<([A-Za-z_][\w.-]*)((?:\s+[\w:.-]+="[^"]*")*)\s*/?>)RE");
  std::smatch match;
  if (std::regex_search(stripped, match, root_re)) {
    std::string tag = match[1].str();
    std::string attrs = match[2].str();
    std::regex xmlns_re(R"RE(xmlns="([^"]*)")RE");
    std::smatch xmlns_match;
    if (std::regex_search(attrs, xmlns_match, xmlns_re)) {
      return {true, "{" + xmlns_match[1].str() + "}" + tag};
    }
    return {true, tag};
  }
  return {false, "no root element: " + path};
}

}  // namespace ch13_adv_network
