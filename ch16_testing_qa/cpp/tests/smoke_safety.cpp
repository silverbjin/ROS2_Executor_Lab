#include "robot_utils/safety.hpp"
#include <iostream>
#include <limits>

int main() {
    int failed = 0;
    auto check = [&](const char* name, bool ok) {
        std::cout << (ok ? "PASS: " : "FAIL: ") << name << '\n';
        if (!ok) ++failed;
    };
    auto near = [](double a, double b) { return std::abs(a-b) < 1e-6; };
    auto invalid = [](double v, double a) {
        try { computeStopDistance(v,a); }
        catch (const std::invalid_argument&) { return true; }
        return false;
    };
    check("ZeroSpeed", computeStopDistance(0)==0);
    check("IncreasesWithSpeed", computeStopDistance(2)>computeStopDistance(1));
    check("Formula", near(computeStopDistance(2,2),1));
    check("NegativeSpeed", invalid(-1,1.5));
    check("ZeroDeceleration", invalid(1,0));
    check("NonFiniteInput", invalid(std::numeric_limits<double>::quiet_NaN(),1.5));
    check("SpeedDoubled", near(computeStopDistance(2),4*computeStopDistance(1)));
    check("DecelerationDoubled", near(computeStopDistance(2,2),computeStopDistance(2,1)/2));
    return failed ? 1 : 0;
}
