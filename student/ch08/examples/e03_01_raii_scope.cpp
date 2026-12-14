// E03-01 | CH08 C++17 | independent educational example; mock data only.
#include <iostream>
#include <fstream>
#include <filesystem>
#include <string>

struct Tracker {
    int acquired = 0, released = 0;

    void acquire() {
        ++acquired;
        std::cout << "acquire\n";
    }

    void release() {
        ++released;
        std::cout << "release\n";
    }
};

struct Resource {
    Tracker& t;

    explicit Resource(Tracker& tracker)
        : t(tracker) {
        t.acquire();
    }

    Resource(const Resource&) = delete;
    Resource& operator=(const Resource&) = delete;

    ~Resource() { /* TODO T1: release the acquired resource. */
    }
};

void manual(Tracker& t) {
    t.acquire();
    t.release();
}

void managed(Tracker& t, bool early) {
    Resource r(t);
    (void)early;
    // TODO T2: return early if requested.
    std::cout << "work\n";
}

void result(const char* label, const Tracker& t) {
    std::cout << "caller_after\n"
              << label << ".acquire=" << t.acquired << "\n"
              << label << ".release=" << t.released << '\n';
}

bool write_record(const std::filesystem::path& p, bool early) {
    std::ofstream out(p);
    if (!out)
        return false;
    out << "lesson-record\n";
    out.flush(); // Check the stream, not a durability guarantee.
    if (!out)
        return false;
    if (early)
        return true;
    std::cout << "file_work\n";
    return true; // Stream destructor closes on both normal returns.
}

bool verify_file(const std::filesystem::path& p) {
    std::ifstream in(p);
    std::string line, extra;
    return static_cast<bool>(std::getline(in, line)) && line == "lesson-record" &&
           !std::getline(in, extra) && in.eof() && !in.bad();
}

int main(int argc, char** argv) {
    // Set true only after completing the TODO expressions.
    constexpr bool ready = false;
    if (!ready) {
        std::cout << "NOT_READY\n";
        return 2;
    }

    Tracker a, b, c;
    manual(a);
    result("manual_normal", a);
    managed(b, false);
    result("raii_normal", b);
    managed(c, true);
    result("raii_early", c);
    // Use a fresh directory created under the current working directory only.
    if (argc == 2 && std::string(argv[1]) == "--file-demo") {
        namespace fs = std::filesystem;
        const fs::path dir = "raii_file_results";
        std::error_code ec;
        if (!fs::create_directory(dir, ec)) {
            std::cerr << "fresh directory required\n";
            return 1;
        }
        for (bool early : {false, true}) {
            const auto p = dir / (early ? "early.txt" : "normal.txt");
            const bool ok = write_record(p, early) && verify_file(p);
            std::cout << std::boolalpha << (early ? "file_early=" : "file_normal=") << ok << '\n';
            if (!ok) {
                std::cerr << "file verification failed\n";
                return 1;
            }
        }
    } else if (argc != 1) {
        std::cerr << "usage: binary [--file-demo]\n";
        return 1;
    }
}
