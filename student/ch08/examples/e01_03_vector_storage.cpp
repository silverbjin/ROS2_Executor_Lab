// E01-03 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <vector>
#include <cstddef>

int main() {
    int a[]{4, 12, 8, 25};
    std::vector<int> v{4, 12, 8, 25}, empty;
    bool contiguous = true;
    for (std::size_t j = 0; j < v.size(); ++j)
        contiguous &= (&v[j] == v.data() + j);
    std::cout << std::boolalpha << "array_count=" << sizeof(a) / sizeof(a[0])
              << "\narray_bytes=" << sizeof(a) << "\nint_bytes=" << sizeof(int)
              << "\nvector_size=" << v.size() << "\ncapacity=" << v.capacity()
              << "\nvector_object_bytes=" << sizeof(v)
              << "\narray_address=" << static_cast<const void*>(&a)
              << "\nvector_address=" << static_cast<const void*>(&v)
              << "\nvector_data=" << static_cast<const void*>(v.data())
              << "\ncontiguous=" << contiguous << "\nempty_size=" << empty.size()
              << "\nempty_skip=" << empty.empty() << '\n';
    std::vector<double> large;
    for (int j = 0; j < 90; ++j)
        for (double d : {0.4, 1.2, 0.8, 2.5})
            large.push_back(d);
    bool lc = true;
    for (std::size_t j = 0; j < large.size(); ++j)
        lc &= (&large[j] == large.data() + j);
    std::cout << "large_size=" << large.size() << "\nlarge_capacity=" << large.capacity()
              << "\ndouble_bytes=" << sizeof(double)
              << "\npayload_bytes=" << large.size() * sizeof(double) << "\nlarge_contiguous=" << lc
              << '\n';
}
