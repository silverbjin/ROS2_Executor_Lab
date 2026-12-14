// E04-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>

class Base {
public:
    const char* plain() const {
        return "BASE";
    }

    virtual const char* dynamic() const {
        return "BASE";
    }

    virtual ~Base() = default;
};

class Derived : public Base {
public:
    const char* plain() const {
        return "DERIVED";
    }

    const char* dynamic() const override {
        return "DERIVED";
    }
};

int main() {
    Derived obj;
    const Base& ref = obj;
    std::cout << "base_ref_nonvirtual=" << ref.plain() << "\nbase_ref_virtual=" << ref.dynamic()
              << "\nderived_direct_nonvirtual=" << obj.plain() << '\n';
}
