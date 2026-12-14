// E03-03 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <memory>
#include <vector>

struct SensorData {
    int& destroyed;
    const int id = 9;
    const std::vector<double> scan{0.4, 1.2, 0.8, 2.5};

    explicit SensorData(int& d)
        : destroyed(d) {
    }

    ~SensorData() {
        ++destroyed;
        std::cout << "destroy:sensor_data\n";
    }
};

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    int destroyed = 0;
    auto a = std::make_shared<const SensorData>(destroyed); // sensor processing
    std::cout << "A(sensor).count=" << a.use_count() << '\n';
    std::shared_ptr<const SensorData> b; // TODO T1: share A's ownership.
    std::cout << "B(control).count=" << a.use_count() << '\n';
    {
        auto c = b; // logging
        std::cout << std::boolalpha << "C(log).count=" << a.use_count()
                  << "\nsame_object=" << (a.get() == b.get() && a.get() == c.get()) << '\n';
    }
    std::cout << "C_end.count=" << a.use_count() << '\n';
    b.reset();
    std::cout << "B_end.count=" << a.use_count() << "\nbefore_last_destroy=" << destroyed << '\n';
    // TODO T2: release the final strong owner.
    std::cout << "A_end.count=" << a.use_count() << "\ndestroy_count=" << destroyed << '\n';
}
