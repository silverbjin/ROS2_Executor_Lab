// E06-03 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <vector>
#include <cstddef>

void compare(std::size_t n) {
    std::vector<int> reserved, plain;
    reserved.reserve(n);
    auto initial = reserved.capacity();
    std::cout << "n=" << n << "\nreserved_size_initial=" << reserved.size()
              << "\ncapacity_initial=" << initial << '\n';
    bool stable = true;
    std::size_t changes = 0, last = plain.capacity();
    std::cout << "no_reserve_trace=" << last;
    for (std::size_t j = 0; j < n; ++j) {
        reserved.push_back(static_cast<int>(j));
        plain.push_back(static_cast<int>(j));
        stable &= reserved.capacity() == initial;
        if (plain.capacity() != last) {
            last = plain.capacity();
            ++changes;
            std::cout << ',' << last;
        }
    }
    std::cout << std::boolalpha << "\nfinal_size=" << reserved.size()
              << "\nreserved_capacity_unchanged=" << stable << "\nno_reserve_changes=" << changes
              << "\nvalues_equal=" << (reserved == plain) << '\n';
}

int main() {
    compare(8);
    compare(360);
}
