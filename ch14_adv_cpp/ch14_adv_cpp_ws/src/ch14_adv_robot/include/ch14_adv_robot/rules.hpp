// Python 원본 대응: ch14_adv_ws/src/ch14_adv_robot/ch14_adv_robot/rules.py
// LAB-A1 표준 점검 규칙. ROS 없이 URDF 텍스트만으로 시험한다.
// REP-105/103 관점의 최소 점검: 프레임 이름 소문자 snake_case,
// 선행 슬래시 금지, 필수 프레임 존재, 고정 장착 센서는 축 정렬(rpy=0),
// 자식은 부모 하나만, 루트 base_link는 부모가 없어야 한다.
//
// Python판은 xml.etree로 XML을 파싱했지만, C++ 표준 라이브러리에는
// XML 파서가 없어 정규식(std::regex)으로 태그를 뽑는다. 점검 목적에는
// 충분하지만, 본격 XML 처리는 tinyxml2 같은 라이브러리를 쓴다.
#pragma once

#include <array>
#include <cmath>
#include <map>
#include <regex>
#include <sstream>
#include <string>
#include <vector>

namespace ch14_adv_robot {

// [문법] inline constexpr 배열 상수. Python 튜플 상수 REQUIRED_FRAMES 대응.
inline constexpr std::array<const char *, 6> kRequiredFrames{
  "base_link", "lidar_link", "camera_link",
  "pan_link", "tilt_link", "ptz_camera_link"};
inline constexpr double kEps = 1e-9;

// 문자열 "0 0 3.14"를 double 3개로 나눈다. Python _floats() 대응.
inline std::array<double, 3> parse_floats(const std::string & text)
{
  std::array<double, 3> values{0.0, 0.0, 0.0};
  std::istringstream stream(text);  // 문자열을 입력 스트림처럼 읽는다
  for (int i = 0; i < 3 && stream >> values[i]; ++i) {}
  return values;
}

// URDF 텍스트를 점검해 위반 코드 목록을 반환한다. 빈 목록이면 준수.
inline std::vector<std::string> check_urdf_text(const std::string & text)
{
  std::vector<std::string> links;
  // [문법] raw string R"(...)"는 백슬래시를 이스케이프 없이 쓰는 표기다.
  // Python r"..." 원시 문자열과 같은 역할이다.
  std::regex link_re(R"RE(<link\s+name="([^"]*)")RE");
  // [문법] sregex_iterator는 정규식 매치를 하나씩 순회한다.
  // Python re.finditer()에 해당한다.
  for (auto it = std::sregex_iterator(text.begin(), text.end(), link_re);
    it != std::sregex_iterator(); ++it)
  {
    links.push_back((*it)[1].str());
  }

  std::vector<std::string> violations;
  std::regex name_re(R"(^[a-z][a-z0-9_]*$)");
  // [문법] 범위 기반 for: Python for name in links: 에 해당한다.
  // const auto& 는 원소를 복사하지 않고 읽기 전용으로 빌려 온다.
  for (const auto & name : links) {
    if (!std::regex_match(name, name_re)) {
      violations.push_back("NAME:" + name);
    }
  }
  for (const char * required : kRequiredFrames) {
    bool present = false;
    for (const auto & name : links) {
      if (name == required) {present = true;}
    }
    if (!present) {
      violations.push_back(std::string("MISSING:") + required);
    }
  }

  std::map<std::string, std::string> parents;  // Python dict 대응
  std::regex joint_re(
    R"RE(<joint\s+name="[^"]*"\s+type="([^"]*)">([\s\S]*?)</joint>)RE");
  std::regex parent_re(R"RE(<parent\s+link="([^"]*)")RE");
  std::regex child_re(R"RE(<child\s+link="([^"]*)")RE");
  std::regex rpy_re(R"RE(rpy="([^"]*)")RE");
  for (auto it = std::sregex_iterator(text.begin(), text.end(), joint_re);
    it != std::sregex_iterator(); ++it)
  {
    std::string type = (*it)[1].str();
    std::string body = (*it)[2].str();
    std::smatch match;
    std::string parent, child;
    if (std::regex_search(body, match, parent_re)) {parent = match[1].str();}
    if (std::regex_search(body, match, child_re)) {child = match[1].str();}
    if (parents.count(child) > 0) {
      violations.push_back("MULTIPARENT:" + child);
    }
    parents[child] = parent;
    std::array<double, 3> rpy{0.0, 0.0, 0.0};
    if (std::regex_search(body, match, rpy_re)) {
      rpy = parse_floats(match[1].str());
    }
    // 고정 장착 센서의 축이 REP-103(x 전방)과 어긋나면 좌표가 뒤집힌다.
    if (type == "fixed" &&
      (std::abs(rpy[0]) > kEps || std::abs(rpy[1]) > kEps ||
      std::abs(rpy[2]) > kEps))
    {
      violations.push_back("AXIS:" + child);
    }
  }
  if (parents.count("base_link") > 0) {
    violations.push_back("ROOT:base_link");
  }
  return violations;
}

}  // namespace ch14_adv_robot
