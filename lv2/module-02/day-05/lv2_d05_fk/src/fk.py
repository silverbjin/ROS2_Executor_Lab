"""평면 다링크 팔의 순기구학(FK)."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

from src.transforms import dh_transform


def validate_arm_inputs(
    link_lengths: Sequence[float],
    joint_angles: Sequence[float],
) -> tuple[list[float], list[float]]:
    """링크 길이와 관절각 입력을 검사하고 float 목록으로 반환한다. (제공 코드)"""

    lengths = [float(length) for length in link_lengths]
    angles = [float(angle) for angle in joint_angles]

    if not lengths:
        raise ValueError("링크가 하나 이상 필요합니다.")
    if len(lengths) != len(angles):
        raise ValueError("링크 길이와 관절각의 개수가 같아야 합니다.")
    if any(not math.isfinite(length) or length <= 0.0 for length in lengths):
        raise ValueError("모든 링크 길이는 양의 유한한 수여야 합니다.")
    if any(not math.isfinite(angle) for angle in angles):
        raise ValueError("모든 관절각은 유한한 수여야 합니다.")

    return lengths, angles


def forward_kinematics(
    link_lengths: Sequence[float],
    joint_angles: Sequence[float],
) -> np.ndarray:
    """베이스에서 손끝까지의 동차변환 ``T_0n``을 반환한다.

    TODO 4: 이웃 링크 변환을 누적해 FK 체인을 완성하라.
    힌트: 단위행렬에서 시작해 각 링크의 standard DH 변환을 베이스 쪽에서
    손끝 쪽 순서로 누적하라. 평면 팔에서는 d와 alpha가 어떤 값인지 확인하라.
    관련 슬라이드: S35.
    """

    validate_arm_inputs(link_lengths, joint_angles)
    # dh_transform은 TODO 4에서 사용할 이웃 링크 변환이다.
    _ = dh_transform
    raise NotImplementedError(
        "TODO 4: forward_kinematics(link_lengths, joint_angles)를 구현하라."
    )
