// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/deps_check.py
// 대응 관계: xml.etree 파싱 -> 정규식 기반 태그 추출(외부 XML 라이브러리
//            없이 표준 라이브러리만 사용), ament_index 조회 ->
//            AMENT_PREFIX_PATH 환경 변수에서 share 디렉터리 존재 검사.
// deb/Docker HOLD 문구는 Python판과 동일하게 유지한다.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <map>
#include <regex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

namespace
{
// [문법] 수동 인자 파싱 헬퍼: Python argparse의 --이름 값 형태만 처리한다.
std::string arg_value(int argc, char * argv[], const std::string & name,
  const std::string & fallback = "")
{
  for (int i = 1; i + 1 < argc; ++i) {
    if (name == argv[i]) { return argv[i + 1]; }
  }
  return fallback;
}
}  // namespace

namespace
{
std::string read_file(const std::filesystem::path & path)
{
  std::ifstream in(path);
  std::stringstream buffer;
  buffer << in.rdbuf();
  return buffer.str();
}

// <tag>값</tag> 형태를 모두 뽑는다. Python root.findall(tag)에 대응.
std::vector<std::string> tag_values(const std::string & xml,
  const std::string & tag)
{
  std::vector<std::string> out;
  const std::regex pattern("<" + tag + ">([^<]+)</" + tag + ">");
  for (auto it = std::sregex_iterator(xml.begin(), xml.end(), pattern);
    it != std::sregex_iterator(); ++it)
  {
    out.push_back((*it)[1].str());
  }
  return out;
}

std::string format_list(const std::vector<std::string> & items)
{
  std::string out = "[";
  for (std::size_t i = 0; i < items.size(); ++i) {
    if (i > 0) { out += ", "; }
    out += "'" + items[i] + "'";
  }
  return out + "]";
}

// ament 접두사들에서 share/<pkg> 존재로 설치 여부를 판단한다.
bool package_installed(const std::string & dep)
{
  const char * env = std::getenv("AMENT_PREFIX_PATH");
  if (env == nullptr) { return false; }
  std::stringstream ss(env);
  std::string prefix;
  while (std::getline(ss, prefix, ':')) {
    if (std::filesystem::exists(
        std::filesystem::path(prefix) / "share" / dep))
    {
      return true;
    }
  }
  return false;
}
}  // namespace

int main(int argc, char * argv[])
{
  namespace fs = std::filesystem;
  const fs::path ws = arg_value(argc, argv, "--ws", ".");
  std::map<std::string, std::vector<std::string>> declared;
  // [문법] directory_iterator: Python Path.glob("src/*/package.xml")에 대응.
  for (const auto & entry : fs::directory_iterator(ws / "src")) {
    const auto xml_path = entry.path() / "package.xml";
    if (!fs::exists(xml_path)) { continue; }
    const std::string xml = read_file(xml_path);
    const auto names = tag_values(xml, "name");
    if (names.empty()) { continue; }
    std::vector<std::string> deps;
    for (const char * tag :
      {"depend", "exec_depend", "build_depend", "buildtool_depend"})
    {
      const auto values = tag_values(xml, tag);
      deps.insert(deps.end(), values.begin(), values.end());
    }
    declared[names[0]] = deps;
  }
  std::set<std::string> all_deps_set;
  for (const auto & kv : declared) {
    all_deps_set.insert(kv.second.begin(), kv.second.end());
  }
  const std::vector<std::string> all_deps(
    all_deps_set.begin(), all_deps_set.end());
  std::vector<std::string> missing;
  for (const auto & dep : all_deps) {
    if (declared.count(dep) > 0 || dep.rfind("ament_", 0) == 0) {
      continue;
    }
    if (!package_installed(dep)) { missing.push_back(dep); }
  }
  std::vector<std::string> packages;
  for (const auto & kv : declared) { packages.push_back(kv.first); }
  std::printf("DEPS packages=%s declared=%s missing=%s verdict=%s\n",
    format_list(packages).c_str(), format_list(all_deps).c_str(),
    format_list(missing).c_str(), missing.empty() ? "PASS" : "FAIL");
  std::printf(
    "PACKAGING deb=hold docker=hold reason=ci_container_constraint "
    "scope=dependency_check_only\n");
  std::fflush(stdout);
  return missing.empty() ? 0 : 2;
}
