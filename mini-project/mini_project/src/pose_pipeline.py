"""마일스톤 1 TODO: 좌표 변환 파이프라인 (CH25).

규약: T_base_cam은 카메라 점을 base로 옮긴다(p_base=T_base_cam@p_cam).
합성은 오른쪽 먼저 적용한다. 관련: CH17 벡터·행렬, CH18 회전,
CH19 동차 변환·합성·역변환.
"""

import numpy as np
from transform import _check_T, apply_T, inv_T


class PosePipeline:
    """카메라와 로봇 base 사이의 변환 파이프라인."""

    def __init__(self, T_base_cam):
        self.T_base_cam = _check_T(T_base_cam, "T_base_cam")

    def cam_to_base(self, points_cam):
        """TODO-1: 카메라 점 (3,) 또는 (N,3)을 base 좌표로 변환하라.

        힌트: 제공 함수 apply_T에 어떤 변환을 넘겨야 하는지 규약
        문장 "T_base_cam은 카메라 점을 base로"에서 정하라.
        관련 슬라이드: CH19 동차 변환 적용, CH19 합성 순서.
        """
        raise NotImplementedError("TODO-1 cam_to_base")

    def base_to_cam(self, points_base):
        """TODO-2: base 점을 카메라 좌표로 되돌려라.

        힌트: 역방향 변환은 제공 함수 inv_T로 만들고 apply_T로
        적용한다. 왕복 오차로 검산하라.
        관련 슬라이드: CH19 역변환 [R^T,-R^T t].
        """
        raise NotImplementedError("TODO-2 base_to_cam")

    def object_pose_base(self, T_cam_obj):
        """TODO-3: 물체 포즈 T_cam_obj를 base 기준 T_base_obj로 합성하라.

        힌트: 점이 거치는 순서는 obj->cam->base이며 행렬 합성은
        오른쪽 먼저 적용된다. 순서를 말로 먼저 적어라.
        관련 슬라이드: CH19 합성 T_AC=T_AB@T_BC, 포즈 표현.
        """
        _check_T(T_cam_obj, "T_cam_obj")
        raise NotImplementedError("TODO-3 object_pose_base")
