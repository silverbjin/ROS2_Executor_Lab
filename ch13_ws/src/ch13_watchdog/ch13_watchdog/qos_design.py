"""토픽 5개 QoS 설계표를 출력하고 권장안과 대조한다. ROS 통신은 하지 않는다."""
from .rules import RECOMMENDED, check_design


def main():
    print(f'{"topic":<16} {"reliability":<12} {"durability":<16} depth  근거')
    design = {}
    for topic, (reliability, durability, depth, why) in RECOMMENDED.items():
        design[topic] = (reliability, durability)
        print(f'{topic:<16} {reliability:<12} {durability:<16} {depth:<6} {why}')
    problems = check_design(design)
    if problems:
        for problem in problems:
            print(f'PROBLEM {problem}')
        return 1
    print(f'DESIGN OK topics={len(design)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
