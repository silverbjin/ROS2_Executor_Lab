// E03-05 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <memory>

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

int main() {
    int destroyed = 0;
    auto owner = std::make_shared<Motor>(destroyed);
    std::cout << std::boolalpha << "before_weak=" << owner.use_count() << '\n';
    std::weak_ptr<Motor> observer = owner;
    std::cout << "after_weak=" << owner.use_count() << '\n';
    {
        auto lock = observer.lock();
        std::cout << "during_lock=" << owner.use_count()
                  << "\nlock_live=" << (lock && lock->id == 7) << '\n';
    }
    std::cout << "after_lock=" << owner.use_count() << '\n';
    owner.reset();
    std::cout << "destroy_count=" << destroyed << "\nexpired=" << observer.expired()
              << "\nlock_after_empty=" << (!observer.lock()) << '\n';
}
