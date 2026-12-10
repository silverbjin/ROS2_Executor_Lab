# Ch09 Gazebo serving robot — Design R01 (2026-12-10)
Source: TeamSparta Ch09 ROS2 execution model, instructor-supplied Notion export (not redistributed).
User-approved: 240 min theory + 180 min lab; problem-first demonstration, progressive difficulty, diagrams and executable code; restaurant serving robot from lightweight to semi-product; Gazebo; execution principles with optional architecture depth.
## Requirements and coverage
LO01 ROS2 computation graph and decoupling: D01 publisher/message, D02 independent nodes, C++/Python interoperability and loose coupling.
LO02 event-driven callbacks and timers: D03 scan snapshot, D04 spin, D05 multi-rate.
LO03 executor/spin and blocking diagnosis: D04–06.
LO04 multithread executor and callback groups for multi-rate: D07–10.
Preserve original four exercises: talker/listener + graph/echo/hz; stop talker and observe listener; predict 0.5s sleep in scan callback and propose short callbacks or multithread/group; compare start/end logs for same vs distinct groups. Preserve five-question 10-point assessment: node, spin, 2s sleep, concurrency risk/mitigation, multiple nodes per process.
## Demo design
D00 physical stop delay vs improvement; D01 velocity publisher; D02 order node; D03 scan/obstacle detection and freshness; D04 no-spin vs spin; D05 20ms control/50ms perception/1s status + spin_once; D06 80ms workload, 20ms control plus original 0.5s scan blocking; D07 Single, Multi(4) default, split, Reentrant; D08 compound state race and mutex; D09 asynchronous kitchen service and bounded deadlock illustration; D10 integration (order, path following, camera, status, lightweight GUI).
Use WSL2 Ubuntu 24.04, Jazzy, Harmonic, Waffle Pi. Original Humble/22.04 remains separate compatibility HOLD. Installed bridge expects TwistStamped, not Twist. Scan, odometry, image_raw. Use actual Gazebo physical motion and ROS sensor data. Nav2 and actual deep model excluded from required work. One command authority, stop latch, freshness, velocity bounds and bounded simulation-only runs. Node != process; readiness != global FIFO; timer release != callback start; concurrency != hard realtime; sleep != CPU inference. GIL/worker optional.
## Gates
P01 educational decisions approved; P02 original mapping complete at design level; P03 architecture design; P04 representative pilot pass scoped; P05 identical start and obstacle, repeated alternating conditions >=3 per mode, stop request->zero command and observed stop position, GUI screenshot, RTF, cleanup. P06 representative teaching slides after validated data. P07 full D00–D10, P08/09 teaching package, P10 full student environment acceptance.
## P04 evidence
Actual WSL2 Jazzy Gazebo GUI launch (not visually inspected), Empty World, Waffle Pi; 4s per mode, speed .08m/s, control 20ms, simulated 80ms sleep/250ms period. One each, different starting positions; no physical stop or actual image analysis. Single/default/split: max gaps 95.31032/97.617534/33.03925 ms; control counts 155/154/201; >40ms 15/16/0; overlap 0/16, 0/15, 15/15; odom delta .2825/.2931/.2768 m. Independent CSV recomputation PASS. Shutdown server 139 and rclpy Destroyable warning HOLD, no residual processes observed. P04 is not safety or real-time certification.
Source SHA256 ced911b491a34e7315572fc7f554a241abc9df8c1236f3558ce3974fb5dee212
CSV SHA256 single 8d9b37c9ad09c864a81530068e45aa34ab42826ce21739a920d0f23af1dc79ad; default 8cacf0751dc582c922df410a77b5448f4308b3e4625ad95286868a08e0debaf3; split 918bf5f7ab205d493308d9f9897e18f9f1ad0a2639a18cd1735f92daa17f0f42.
Gazebo log 580047ff1ea5fe0cf8e9ed83c5bfe5152ad99e78b654c2ca29d9594b3ad4fe8b; summary 1245f63089017bdb3ccfb26f24b68b2d34c51b6282d48046183b9bcfc3142965.
## Management
Use feature branch feat/ch09-gazebo-serving-demo, preserve R02 and main, no merge until separate acceptance. Public repo: original Notion ZIP/figures and instructor-only materials not published; independently written mapping and code only. All new designs, source, tests, receipts committed; no paid resources.
