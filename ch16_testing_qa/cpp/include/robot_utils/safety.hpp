#pragma once
#include <cmath>
#include <stdexcept>

// 단위: v[m/s], decel[m/s²], 반환[m]. ROS 2와 독립.
inline double computeStopDistance(double v, double decel = 1.5)
{
    if (!std::isfinite(v) || !std::isfinite(decel)) {
        throw std::invalid_argument("Inputs must be finite");
    }
    if (v < 0.0 || decel <= 0.0) {
        throw std::invalid_argument("Invalid speed or deceleration");
    }
    return v * v / (2.0 * decel);
}
