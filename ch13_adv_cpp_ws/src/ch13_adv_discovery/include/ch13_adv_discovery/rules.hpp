// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/ch13_adv_discovery/rules.py
// 디스커버리·도메인·네임스페이스 설정 규칙 (ROS 독립).
#pragma once

#include <regex>
#include <string>
#include <utility>
#include <vector>

namespace ch13_adv_discovery {

// 'host:port' 형식과 포트 범위를 검사한다. Python validate_server_addr() 대응.
// 반환값은 (ok, detail) 쌍이다. Python 튜플 반환에 해당한다.
inline std::pair<bool, std::string> validate_server_addr(
  const std::string & addr)
{
  // [문법] std::regex_match는 문자열 전체가 패턴과 일치해야 한다.
  // Python re.fullmatch()에 해당한다.
  std::regex pattern(R"(([A-Za-z0-9._-]+):(\d+))");
  std::smatch match;
  if (!std::regex_match(addr, match, pattern)) {
    return {false, "format"};
  }
  long long port = 0;
  try {
    port = std::stoll(match[2].str());
  } catch (const std::exception &) {
    // Python int는 무제한이라 거대한 포트도 범위 검사로 떨어진다.
    // C++ 변환이 넘치는 경우도 같은 "port" 판정으로 맞춘다.
    return {false, "port"};
  }
  if (port < 1 || port > 65535) {
    return {false, "port"};
  }
  return {true, match[1].str()};
}

// ROS_DOMAIN_ID 유효 범위 0..232, 102 이상은 포트 충돌 주의.
inline std::pair<bool, std::string> validate_domain_id(int domain_id)
{
  if (domain_id < 0 || domain_id > 232) {
    return {false, "range"};
  }
  if (domain_id > 101) {
    return {true, "warn_port_range"};
  }
  return {true, "ok"};
}

inline std::pair<bool, std::string> validate_namespace(
  const std::string & ns)
{
  // Python판 조건식의 연산자 우선순위까지 그대로 옮겼다:
  // (선행 슬래시 없음) 또는 (끝 슬래시이면서 길이 2 이상)이면 형식 오류.
  bool starts_with_slash = !ns.empty() && ns.front() == '/';
  bool ends_with_slash = !ns.empty() && ns.back() == '/';
  if (!starts_with_slash || (ends_with_slash && ns.size() > 1)) {
    return {false, "format"};
  }
  if (!std::regex_match(ns, std::regex(R"(/[A-Za-z0-9_/]+)"))) {
    return {false, "chars"};
  }
  return {true, "ok"};
}

// Discovery Server 클라이언트 환경변수 집합. Python discovery_env() 대응.
// 출력 순서를 Python판 dict 삽입 순서와 맞추려고 vector를 쓴다.
inline std::vector<std::pair<std::string, std::string>> discovery_env(
  const std::string & server_addr)
{
  return {
    {"ROS_DISCOVERY_SERVER", server_addr},
    {"ROS_AUTOMATIC_DISCOVERY_RANGE", "OFF"},
  };
}

// Python check_config() 대응. 위반 코드 목록을 돌려준다.
inline std::vector<std::string> check_config(
  const std::string & server_addr, int domain_id,
  const std::string & ns)
{
  std::vector<std::string> violations;
  if (!validate_server_addr(server_addr).first) {
    violations.push_back("SERVER_ADDR");
  }
  if (!validate_domain_id(domain_id).first) {
    violations.push_back("DOMAIN_ID");
  }
  if (!validate_namespace(ns).first) {
    violations.push_back("NAMESPACE");
  }
  return violations;
}

}  // namespace ch13_adv_discovery
