// E02-02 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <optional>

struct SensorData {
    int value;
};

std::optional<int> read_pointer(const SensorData* p) {
    (void)p;
    // TODO T1: guard nullptr, then read the live target.
    return std::nullopt;
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    const SensorData owner{42};
    const SensorData& ref = owner;
    const SensorData* observer = &owner;
    auto value = read_pointer(observer), absent = read_pointer(nullptr);
    std::cout << "ref_value=" << ref.value << "\npointer_value=";
    if (value)
        std::cout << *value;
    else
        std::cout << "ABSENT";
    std::cout << "\nnull_result=";
    if (absent)
        std::cout << *absent;
    else
        std::cout << "ABSENT";
    std::cout << "\nowner_value=" << owner.value << '\n';
}
