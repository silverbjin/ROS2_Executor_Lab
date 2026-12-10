# ROS 2 Executor Lab — CI validation only
This public repository contains testable ROS 2 simulation code and CI infrastructure. It is not a student distribution repository or the authoritative instructor archive.
The private instructor repository manages design, teaching materials, owner-PC traces, approvals, and final evidence. Never publish these materials, personal machine data, or credentials to this CI repository.
- Legacy Executor CI: `ci/ros2-executor-lab`, workflow `executor-demo-ci.yml`.
- Gazebo P05 CI: `ci/ch09-gazebo-serving-demo`, workflow `gazebo-p05-contract-ci.yml`.
- Tests are simulation-only; CI is not certification of robot safety or hard real-time behavior. A green contract check is not a Gazebo GUI or owner acceptance run.
Previous public commits are retained for traceability. New changes must contain only reviewed CI-required files.
