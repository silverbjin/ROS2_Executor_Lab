// E05-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <iomanip>
#include <array>
#include <optional>

double clamp_double(double v, double lo, double hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

int clamp_int(int v, int lo, int hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

template <class T>
T clamp_value(T v, T lo, T hi) {
    (void)lo;
    (void)hi;
    // TODO T1: lower/upper/inside comparison; replace placeholder.
    return v;
}

template <class T>
std::optional<T> checked(T v, T lo, T hi) {
    if (lo > hi)
        return std::nullopt;
    return clamp_value(v, lo, hi);
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    bool same = true;
    std::cout << std::fixed << std::setprecision(1) << "double=";
    bool first = true;
    for (double v : {1.7, -1.4, 0.4, -1.0, 1.0}) {
        auto r = checked(v, -1.0, 1.0);
        if (!r)
            return 1;
        same &= (*r == clamp_double(v, -1.0, 1.0));
        std::cout << (first ? "" : ",") << *r;
        first = false;
    }
    std::cout << "\nint=";
    first = true;
    for (int v : {300, -5, 120, 0, 255}) {
        auto r = checked(v, 0, 255);
        if (!r)
            return 1;
        same &= (*r == clamp_int(v, 0, 255));
        std::cout << (first ? "" : ",") << *r;
        first = false;
    }
    std::cout << "\nequal_bounds=" << *checked(0, 2, 2)
              << "\ninvalid_bounds=" << (checked(0, 2, 1) ? "UNEXPECTED" : "REJECTED")
              << std::boolalpha << "\nbaseline_equal=" << same << '\n';
}
