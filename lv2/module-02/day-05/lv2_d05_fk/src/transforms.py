"""동차변환의 기본 블록.

규약
----
- 길이 단위는 m, 각도 단위는 rad이다.
- ``T_AB``는 B 좌표계의 점을 A 좌표계로 표현하는 변환이다.
- standard DH를 사용한다.
"""

from __future__ import annotations

import math

import numpy as np


def _validate_finite_scalar(name: str, value: float) -> float:
    """입력값을 float로 바꾸고 유한한 수인지 확인한다."""

    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name}은(는) 유한한 수여야 합니다: {value!r}")
    return number


def rot_x(alpha: float) -> np.ndarray:
    """x축 회전을 4x4 동차변환으로 반환한다. (제공 코드)"""

    alpha = _validate_finite_scalar("alpha", alpha)
    cosine = math.cos(alpha)
    sine = math.sin(alpha)

    return np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, cosine, -sine, 0.0],
            [0.0, sine, cosine, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def trans_z(distance: float) -> np.ndarray:
    """z축 이동을 4x4 동차변환으로 반환한다. (제공 코드)"""

    distance = _validate_finite_scalar("distance", distance)
    transform = np.eye(4, dtype=float)
    transform[2, 3] = distance
    return transform


def rot_z(theta: float) -> np.ndarray:
    """z축 회전을 4x4 동차변환으로 반환한다.

    TODO 1: z축 회전행렬을 완성하라.
    힌트: x축 단위벡터가 회전 뒤 어느 방향을 향하는지 먼저 적고,
    사인 항의 부호가 열마다 어떻게 달라지는지 확인하라.
    관련 슬라이드: S16.
    """

    _validate_finite_scalar("theta", theta)
    raise NotImplementedError("TODO 1: rot_z(theta)를 구현하라.")


def trans_x(length: float) -> np.ndarray:
    """x축 이동을 4x4 동차변환으로 반환한다.

    TODO 2: x축 이동 변환을 완성하라.
    힌트: 회전 부분은 그대로 두고, 이동량은 동차변환의 마지막 열에서
    어느 행에 들어가는지 확인하라.
    관련 슬라이드: S18.
    """

    _validate_finite_scalar("length", length)
    raise NotImplementedError("TODO 2: trans_x(length)를 구현하라.")


def dh_transform(theta: float, d: float, a: float, alpha: float) -> np.ndarray:
    """standard DH 파라미터 한 행을 4x4 동차변환으로 반환한다.

    TODO 3: standard DH 변환을 완성하라.
    힌트: 관절축 회전, 관절축 이동, 링크 길이 이동, 링크 비틀림 회전의
    네 동작을 어떤 순서로 합성하는지 강의의 DH 정의를 다시 확인하라.
    관련 슬라이드: S29.
    """

    _validate_finite_scalar("theta", theta)
    _validate_finite_scalar("d", d)
    _validate_finite_scalar("a", a)
    _validate_finite_scalar("alpha", alpha)
    raise NotImplementedError("TODO 3: dh_transform(theta, d, a, alpha)를 구현하라.")
