#pragma once
namespace ch16_safety_cpp {
// P03 section 4 boundary contract, shared with the Python rules.
// Throws std::invalid_argument on negative speed, decel <= 0,
// NaN or infinity. TODO-3 (student): reimplement in the exercise copy.
double compute_stop_distance(double v, double decel);
}  // namespace ch16_safety_cpp
