// E03-02 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <memory>
#include <string>

struct Motor {
    int id;
    std::string label;
    int& creates;
    int& destroys;

    Motor(int n, const char* l, int& c, int& d)
        : id(n),
          label(l),
          creates(c),
          destroys(d) {
        ++creates;
        std::cout << "create:" << label << '\n';
    }

    ~Motor() {
        ++destroys;
        std::cout << "destroy:" << label << '\n';
    }
};

std::unique_ptr<Motor> factory(int& c, int& d) {
    (void)c;
    (void)d;
    // TODO T1: construct an owned Motor via make_unique.
    return nullptr;
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    int c = 0, d = 0;
    {
        auto owner = factory(c, d);
        if (!owner)
            return 1;
        {
            const Motor* observer = owner.get();
            std::cout << "reset_case.observe=" << observer->id << '\n';
        }
        // TODO T2: release the ownership explicitly.
        std::cout << std::boolalpha << "reset_case.owner_null=" << (!owner) << '\n';
    }
    std::cout << "reset_case.create=" << c << "\nreset_case.destroy=" << d << '\n';
    c = d = 0;
    {
        auto owner = factory(c, d);
        if (!owner)
            return 1;
        std::cout << "scope_case.observe=" << owner->id << '\n';
    }
    std::cout << "scope_case.create=" << c << "\nscope_case.destroy=" << d << '\n';
    c = d = 0;
    std::cout << "mixed_begin\n";
    {
        Motor local(7, "local_motor", c, d);
        auto owner = factory(c, d);
        if (!owner)
            return 1;
    }
    std::cout << "mixed_end\nmixed.create=" << c << "\nmixed.destroy=" << d << '\n';
}
