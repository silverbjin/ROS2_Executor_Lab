// E01-04 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <new>

struct Motor {
    int id;
    int& destroys;

    Motor(int i, int& d)
        : id(i),
          destroys(d) {
        std::cout << "create:" << id << '\n';
    }

    ~Motor() {
        ++destroys;
        std::cout << "destroy:" << id << '\n';
    }
};

int main() {
    int destroys = 0;
    Motor* owner = new (std::nothrow) Motor(7, destroys);
    if (!owner) {
        std::cerr << "allocation failed\n";
        return 1;
    }
    {
        const Motor* observer = owner;
        std::cout << "observe:" << observer->id << '\n';
    }
    std::cout << "observer_scope_end\nobserve_owner:" << owner->id << '\n';
    delete owner;
    owner = nullptr;
    std::cout << std::boolalpha << "owner_null=" << (owner == nullptr)
              << "\ndestroy_count=" << destroys << '\n';
}
