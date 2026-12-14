// E01-02 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>

struct Motor {
    char label;

    explicit Motor(char c)
        : label(c) {
        std::cout << "create:" << label << '\n';
    }

    ~Motor() {
        std::cout << "destroy:" << label << '\n';
    }
};

void counters() {
    int automatic = 0;
    static int persistent = 0;
    ++automatic;
    // TODO T1: increment the persistent counter.
    std::cout << "auto=" << automatic << ",static=" << persistent << '\n';
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    counters();
    // TODO T2: call counters a second time.
    Motor a('A'), b('B');
    { Motor c('C'); }
}
