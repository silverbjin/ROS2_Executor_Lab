// E02-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <vector>
#include <numeric>
#include <iomanip>

template <class T>
struct SensorData {
    std::vector<T> values;
    int& copies;

    SensorData(const std::vector<T>& v, int& c)
        : values(v),
          copies(c) {
    }

    SensorData(const SensorData& o)
        : values(o.values),
          copies(o.copies) {
        ++copies;
    }
};

template <class T>
T sum_value(SensorData<T> x) {
    return std::accumulate(x.values.begin(), x.values.end(), T{});
}

template <class T>
T sum_ref(SensorData<T> x) /* TODO T1: change only parameter passing */ {
    return std::accumulate(x.values.begin(), x.values.end(), T{});
}

template <class T>
void compare(const char* label, const std::vector<T>& input) {
    int copies = 0;
    SensorData<T> original(input, copies);
    copies = 0;
    T a = sum_value(original);
    int vc = copies;
    copies = 0;
    T b = sum_ref(original);
    std::cout << std::boolalpha << std::setprecision(15) << label << ".value_checksum=" << a << "\n"
              << label << ".value_copies=" << vc << "\n"
              << label << ".ref_checksum=" << b << "\n"
              << label << ".ref_copies=" << copies << "\n"
              << label << ".size=" << original.values.size() << "\n"
              << label << ".original_unchanged=" << (original.values == input) << '\n';
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    compare("basic", std::vector<int>{4, 12, 8, 25});
    std::vector<double> large;
    for (int j = 0; j < 90; ++j)
        for (double d : {0.4, 1.2, 0.8, 2.5})
            large.push_back(d);
    compare("large", large);
}
