// Passive Gazebo Transport observation. Linux CLOCK_MONOTONIC matches Python monotonic_ns.
#include <gz/transport/Node.hh>
#include <gz/msgs/laserscan.pb.h>
#include <gz/msgs/world_stats.pb.h>
#include <time.h>
#include <atomic>
#include <fstream>
#include <mutex>
#include <thread>
#include <chrono>
#include <csignal>
std::atomic<bool> run{true};
void stop(int){run=false;}
long long ns(){timespec t{};clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000LL+t.tv_nsec;}
template<class T> long long stamp(const T &t){return t.sec()*1000000000LL+t.nsec();}
int main(int argc,char**argv){
 if(argc!=2)return 2;
 std::ofstream f(argv[1]);if(!f)return 3;
 std::mutex m;gz::transport::Node n;
 auto scan=[&](const gz::msgs::LaserScan& x){auto t=ns();std::lock_guard<std::mutex> g(m);f<<"scan,"<<t<<","<<stamp(x.header().stamp())<<",0\n";};
 auto stats=[&](const gz::msgs::WorldStatistics& x){auto t=ns();std::lock_guard<std::mutex> g(m);f<<"stats,"<<t<<","<<stamp(x.sim_time())<<","<<stamp(x.real_time())<<"\n";};
 if(!n.Subscribe<gz::msgs::LaserScan>("/scan",scan)||!n.Subscribe<gz::msgs::WorldStatistics>("/world/default/stats",stats))return 4;
 std::signal(SIGINT,stop);std::signal(SIGTERM,stop);
 while(run){std::this_thread::sleep_for(std::chrono::milliseconds(200));std::lock_guard<std::mutex> g(m);f.flush();}
 n.Unsubscribe("/scan");n.Unsubscribe("/world/default/stats");return 0;
}
