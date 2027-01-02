"""FK 자세와 작업공간 시각화."""

from __future__ import annotations

import argparse
import math
from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.fk import forward_kinematics, validate_arm_inputs
from src.transforms import dh_transform


def _validate_joint_limits(
    joint_limits: Sequence[Sequence[float]],
    joint_count: int,
) -> list[tuple[float, float]]:
    """관절 제한 입력을 검사한다. (제공 코드)"""

    limits = [(float(lower), float(upper)) for lower, upper in joint_limits]

    if len(limits) != joint_count:
        raise ValueError("관절 제한의 개수가 링크 개수와 같아야 합니다.")
    if any(not math.isfinite(lower) or not math.isfinite(upper) for lower, upper in limits):
        raise ValueError("모든 관절 제한은 유한한 수여야 합니다.")
    if any(lower > upper for lower, upper in limits):
        raise ValueError("관절 제한의 하한은 상한보다 클 수 없습니다.")

    return limits



def joint_positions(
    link_lengths: Sequence[float],
    joint_angles: Sequence[float],
) -> np.ndarray:
    """베이스와 각 관절·손끝의 평면 좌표를 ``(n+1, 2)`` 배열로 반환한다.

    TODO 5: 자세 그림에 필요한 좌표를 추출하라.
    힌트: 변환을 하나씩 누적하면서 각 중간 변환의 위치 열에서 x와 y를
    수집하라. 첫 좌표는 베이스 원점이다.
    관련 슬라이드: S43.
    """

    validate_arm_inputs(link_lengths, joint_angles)
    _ = dh_transform
    raise NotImplementedError("TODO 5: joint_positions(...)를 구현하라.")


def sample_workspace(
    link_lengths: Sequence[float],
    joint_limits: Sequence[Sequence[float]],
    samples_per_joint: int = 41,
) -> np.ndarray:
    """관절 제한 안에서 격자 샘플링한 손끝 좌표를 ``(N, 2)`` 배열로 반환한다.

    TODO 6: 작업공간 샘플링을 완성하라.
    힌트: 각 관절 범위를 같은 간격으로 나누고 모든 조합에 FK를 적용하라.
    도달 가능한 최대 반경과 실제 샘플 점의 분포를 구분해 해석하라.
    관련 슬라이드: S45.
    """

    lengths, _ = validate_arm_inputs(link_lengths, [0.0] * len(link_lengths))
    _validate_joint_limits(joint_limits, len(lengths))
    if samples_per_joint < 2:
        raise ValueError("samples_per_joint는 2 이상이어야 합니다.")
    _ = forward_kinematics
    raise NotImplementedError("TODO 6: sample_workspace(...)를 구현하라.")



def plot_arm(
    link_lengths: Sequence[float],
    joint_angles: Sequence[float],
    output_path: str | Path,
) -> Path:
    """팔 자세 그림을 저장하고 저장 경로를 반환한다. (제공 코드)"""

    positions = joint_positions(link_lengths, joint_angles)
    reach = float(sum(link_lengths))

    figure, axis = plt.subplots(figsize=(6, 6))
    axis.plot(positions[:, 0], positions[:, 1], marker="o", linewidth=3)
    axis.scatter([0.0], [0.0], marker="s", label="base")
    axis.scatter(positions[-1, 0], positions[-1, 1], marker="*", s=180, label="end effector")
    axis.set_xlim(-reach * 1.1, reach * 1.1)
    axis.set_ylim(-reach * 1.1, reach * 1.1)
    axis.set_aspect("equal", adjustable="box")
    axis.grid(True, alpha=0.3)
    axis.set_xlabel("x [m]")
    axis.set_ylabel("y [m]")
    axis.set_title("Planar arm forward kinematics")
    axis.legend()

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(output, dpi=160)
    plt.close(figure)
    return output


def plot_workspace(
    link_lengths: Sequence[float],
    joint_limits: Sequence[Sequence[float]],
    output_path: str | Path,
    samples_per_joint: int = 41,
) -> Path:
    """작업공간 샘플 그림을 저장하고 저장 경로를 반환한다. (제공 코드)"""

    points = sample_workspace(link_lengths, joint_limits, samples_per_joint)
    reach = float(sum(link_lengths))

    figure, axis = plt.subplots(figsize=(6, 6))
    axis.scatter(points[:, 0], points[:, 1], s=4, alpha=0.45)
    axis.scatter([0.0], [0.0], marker="s", label="base")
    axis.set_xlim(-reach * 1.1, reach * 1.1)
    axis.set_ylim(-reach * 1.1, reach * 1.1)
    axis.set_aspect("equal", adjustable="box")
    axis.grid(True, alpha=0.3)
    axis.set_xlabel("x [m]")
    axis.set_ylabel("y [m]")
    axis.set_title("Sampled workspace")
    axis.legend()

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(output, dpi=160)
    plt.close(figure)
    return output


def main() -> None:
    """기본 2링크 모델의 자세·작업공간 그림을 생성한다."""

    parser = argparse.ArgumentParser(description="LV2-D05 FK 그림 생성")
    parser.add_argument("--output-dir", default="outputs", help="그림 저장 폴더")
    parser.add_argument("--theta1-deg", type=float, default=20.0, help="첫 관절각(도)")
    parser.add_argument("--theta2-deg", type=float, default=-35.0, help="둘째 관절각(도)")
    args = parser.parse_args()

    link_lengths = [0.30, 0.25]
    joint_angles = [math.radians(args.theta1_deg), math.radians(args.theta2_deg)]
    output_dir = Path(args.output_dir)

    arm_path = plot_arm(link_lengths, joint_angles, output_dir / "arm_pose.png")
    workspace_path = plot_workspace(
        link_lengths,
        [(-math.pi, math.pi), (-math.pi, math.pi)],
        output_dir / "workspace.png",
        samples_per_joint=73,
    )

    end_effector = forward_kinematics(link_lengths, joint_angles)[:2, 3]
    print(f"end_effector_m=({end_effector[0]:.6f}, {end_effector[1]:.6f})")
    print(f"arm_figure={arm_path}")
    print(f"workspace_figure={workspace_path}")


if __name__ == "__main__":
    main()
