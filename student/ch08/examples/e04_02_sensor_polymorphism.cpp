// E04-02 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <memory>
#include <vector>
#include <string>
#include <utility>

class Sensor {
    std::string name_, kind_, unit_;

protected:
    bool connected_ = true;

public:
    Sensor(std::string name, std::string kind, std::string unit)
        : name_(std::move(name)),
          kind_(std::move(kind)),
          unit_(std::move(unit)) {
    }

    virtual std::vector<double> read() const = 0;

    bool isConnected() const {
        return connected_;
    }

    const std::string& name() const {
        return name_;
    }

    const std::string& kind() const {
        return kind_;
    }

    const std::string& unit() const {
        return unit_;
    }

    virtual ~Sensor() {
        std::cout << "base_destroy:" << name_ << '\n';
    }
};

class Lidar : public Sensor {
public:
    Lidar()
        : Sensor("lidar", "distance", "m") {
    }

    std::vector<double> read() const override {
        return {0.4, 1.2, 0.8, 2.5};
    }

    ~Lidar() override {
        std::cout << "derived_destroy:lidar\n";
    }
};

class Imu : public Sensor {
public:
    Imu()
        : Sensor("imu", "attitude", "rad") {
    }

    std::vector<double> read() const override {
        return {}; /* TODO T1: yaw payload */
    }

    ~Imu() override {
        std::cout << "derived_destroy:imu\n";
    }
};

void read_all(const std::vector<std::unique_ptr<Sensor>>& sensors) {
    for (const auto& s : sensors) {
        std::cout << std::boolalpha << s->name() << ".connected=" << s->isConnected() << '\n';
        if (!s->isConnected()) {
            std::cout << s->name() << ".route=NO_DATA\n";
            continue;
        }
        auto frame = s->read();
        std::cout << s->name() << ".data=";
        for (std::size_t j = 0; j < frame.size(); ++j)
            std::cout << (j ? "," : "") << frame[j];
        std::cout << "\n"
                  << s->name() << ".size=" << frame.size() << "\n"
                  << s->name() << ".unit=" << s->unit() << '\n';
        const char* route = "REJECTED";
        if (frame.empty())
            route = "NO_DATA";
        else if (s->kind() == "distance" && s->unit() == "m")
            route = "distance";
        else if (s->kind() == "attitude" && s->unit() == "rad")
            route = "attitude";
        std::cout << s->name() << ".route=" << route << '\n';
    }
}

int main() {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    std::vector<std::unique_ptr<Sensor>> sensors;
    sensors.push_back(std::make_unique<Lidar>());
    std::cout << "baseline_begin\n";
    read_all(sensors);
    // TODO T2: register an Imu via unique ownership.
    std::cout << "extended_begin\n";
    read_all(sensors);
    while (!sensors.empty())
        sensors.pop_back();
}
