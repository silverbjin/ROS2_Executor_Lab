// E03-04 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <memory>
#include <utility>
#include <vector>

struct Motor {
    int id = 7;
    int& d;

    explicit Motor(int& n)
        : d(n) {
    }

    ~Motor() {
        ++d;
    }
};

std::vector<double> read_mock() {
    std::vector<double> result{0.4, 1.2, 0.8, 2.5};
    return result; // NRVO may occur; otherwise eligible implicit move.
}

int main() {
    int destroyed = 0;
    {
        auto source = std::make_unique<Motor>(destroyed);
        auto destination = std::move(source);
        std::cout << std::boolalpha << "source_empty=" << (!source)
                  << "\ndest_id=" << destination->id << '\n';
    }
    const auto scan = read_mock();
    std::cout << "destroy_count=" << destroyed << "\nreturned_size=" << scan.size()
              << "\nreturned_first=" << scan.front() << '\n';
}
