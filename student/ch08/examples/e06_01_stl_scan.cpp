// E06-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <algorithm>
#include <vector>
#include <optional>
#include <utility>
using Result = std::pair<std::optional<double>, std::size_t>;

Result manual(const std::vector<double>& scan) {
    if (scan.empty())
        return {std::nullopt, 0};
    double m = scan.front();
    std::size_t n = 0;
    for (double d : scan) {
        if (d < m)
            m = d;
        if (d < 1.0)
            ++n;
    }
    return {m, n};
}

Result stl(const std::vector<double>& scan) {
    if (scan.empty())
        return {std::nullopt, 0};
    auto nearest = scan.begin(); // TODO T1: find minimum iterator.
    int count = 0;               // TODO T2: count distances strictly below 1.0.
    return {*nearest, static_cast<std::size_t>(count)};
}

void compare(const char* label, const std::vector<double>& scan) {
    auto a = manual(scan), b = stl(scan);
    std::cout << label << ".min=";
    if (b.first)
        std::cout << *b.first;
    else
        std::cout << "ABSENT";
    std::cout << "\n"
              << label << ".count=" << b.second << std::boolalpha << "\n"
              << label << ".manual_equal=" << (a == b) << '\n';
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    compare("main", {0.4, 1.2, 0.8, 2.5});
    compare("empty", {});
    compare("boundary", {1.0});
    std::vector<double> large;
    for (int j = 0; j < 90; ++j)
        for (double d : {0.4, 1.2, 0.8, 2.5})
            large.push_back(d);
    compare("large", large);
    const std::vector<double> edge{1.0};
    std::cout << "boundary_le=" << std::count_if(edge.begin(), edge.end(), [](double d) {
        return d <= 1.0;
    }) << '\n';
}
