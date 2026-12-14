// E01-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>

int main() {
    int a = 10, b = 10;
    double gain = 0.5;
    int* p = &a;
    std::cout << std::boolalpha << "value.before=" << a << ',' << b << '\n'
              << "distinct_ab=" << (&a != &b) << "\np_matches_a=" << (p == &a)
              << "\naddress_a=" << static_cast<const void*>(&a)
              << "\naddress_b=" << static_cast<const void*>(&b)
              << "\naddress_p=" << static_cast<const void*>(&p)
              << "\nvalue_p=" << static_cast<const void*>(p) << "\nsizeof_int=" << sizeof(a)
              << "\nsizeof_double=" << sizeof(gain) << "\nsizeof_pointer=" << sizeof(p)
              << "\ngain=" << gain << '\n';
    a = 20; // Direct assignment baseline.
    std::cout << "direct_baseline=" << a << ',' << b << '\n';
    a = 10; // Reset identical starting state.
    // TODO T1: assign 20 through p (B01). B00 intentionally leaves a=10.
    std::cout << "value.after=" << a << ',' << b << "\nderef=" << *p << '\n';
}
