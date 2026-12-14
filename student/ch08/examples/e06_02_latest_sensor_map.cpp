// E06-02 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <vector>
#include <unordered_map>
#include <map>
#include <set>
#include <unordered_set>
#include <array>
#include <tuple>
#include <string>
#include <utility>

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    using Event = std::pair<std::string, double>;
    const std::vector<Event> input{{"battery_V", 12.2}, {"scan_min_m", 0.4}, {"battery_V", 11.8}};
    std::vector<Event> history;
    std::unordered_map<std::string, double> latest;
    for (const auto& e : input) {
        history.push_back(e);
        // TODO T1: update the latest value for the key.
    }
    if (latest.count("battery_V") != 1 || latest.count("scan_min_m") != 1)
        return 1;
    std::cout << "battery_V=" << latest.at("battery_V")
              << "\nscan_min_m=" << latest.at("scan_min_m") << "\nkeys=" << latest.size()
              << "\nlog_size=" << history.size() << '\n';
    auto it = latest.end(); // TODO T2: lookup without inserting.
    std::cout << "imu_yaw_rad=";
    if (it == latest.end())
        std::cout << "ABSENT";
    else
        std::cout << it->second;
    std::cout << "\nsize_after_lookup=" << latest.size() << '\n';
    std::map<std::string, double> ordered(latest.begin(), latest.end());
    std::set<std::string> names;
    std::unordered_set<std::string> hashed;
    std::cout << "ordered_keys=";
    bool first = true;
    for (const auto& e : ordered) {
        std::cout << (first ? "" : ",") << e.first;
        first = false;
    }
    for (const auto& e : history) {
        names.insert(e.first);
        hashed.insert(e.first);
    }
    const std::array<double, 3> xyz{1, 2, 3};
    const std::tuple<std::string, int, double> record{"battery_V", 1, 11.8};
    std::cout << "\nset_size=" << names.size() << "\nunordered_set_size=" << hashed.size()
              << "\narray_size=" << xyz.size() << "\ntuple=" << std::get<0>(record) << ','
              << std::get<1>(record) << ',' << std::get<2>(record) << std::boolalpha
              << "\nstring_equal=" << (std::get<0>(record) == "battery_V") << '\n';
}
