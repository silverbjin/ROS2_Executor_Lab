# C++ 문법-코드 위치 대조표 (치트시트, 학생용)

총괄 평가에서 사용 허용. 문법 항목을 만나면 대표 코드 위치를 열어 확인한다.
Python 대응: auto≈타입 추론(동적 아님), const&≈읽기 전용 참조, vector≈list, map≈dict, 람다≈lambda, shared_ptr≈참조 보관, 템플릿 <타입>≈타입 끼워넣기.

| # | 일차 | 항목 | 대표 코드 위치 |
|---:|---|---|---|
| 1 | Day1 | 왜 문법부터 다시 읽는가? | `-` |
| 2 | Day1 | 파일 하나는 어떻게 나뉘는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:3-14` |
| 3 | Day1 | #pragma once는 왜 있는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/include/ch13_adv_profile/rules.hpp:8-12` |
| 4 | Day1 | ::는 무엇을 뜻하는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:16-23` |
| 5 | Day1 | using 별칭은 왜 쓰는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/include/ch13_adv_profile/common.hpp:16-18` |
| 6 | Day1 | 타입 선언은 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:18-23` |
| 7 | Day1 | auto는 타입을 생략한 것인가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:42-45` |
| 8 | Day1 | const는 위치마다 무엇이 다른가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:50-53` |
| 9 | Day1 | 값·참조·포인터는 어떻게 다른가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:28-31` |
| 10 | Day1 | struct와 class는 무엇이 다른가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/include/ch13_adv_profile/rules.hpp:30-36` |
| 11 | Day1 | 노드 클래스 골격은 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:25-30` |
| 12 | Day1 | 컨테이너는 Python과 어떻게 대응하는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:38-39` |
| 13 | Day1 | 범위 기반 for는 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/include/ch13_adv_profile/rules.hpp:74-76` |
| 14 | Day1 | 구조적 바인딩은 무엇인가? | `docs/ch13/CPP/R01/ch13_cpp_ws/src/ch13_basic/test/test_rules.cpp:17-18` |
| 15 | Day1 | 예측해 보라: 이 줄의 타입은? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:83-83` |
| 16 | Day1 | Day 1 정리와 실습 안내 | `-` |
| 17 | Day2 | 노드 클래스는 왜 이렇게 생겼는가? | `-` |
| 18 | Day2 | 상속 선언은 어떻게 읽는가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/lifecycle_talker.cpp:24-28` |
| 19 | Day2 | 초기화 목록은 왜 본문보다 먼저인가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:28-30` |
| 20 | Day2 | explicit은 무엇을 막는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:28-29` |
| 21 | Day2 | make_shared는 무엇을 만드는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:83-83` |
| 22 | Day2 | 왜 멤버에 보관하는가? | `docs/ch14/CPP/R01/ch14_cpp_ws/src/ch14_basic/src/tree_broadcaster.cpp:92-95` |
| 23 | Day2 | unique_ptr과 shared_ptr은 어떻게 다른가? | `docs/ch14/CPP/R01/ch14_cpp_ws/src/ch14_basic/src/tree_broadcaster.cpp:92-94` |
| 24 | Day2 | 람다 캡처 [this]는 왜 필요한가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:33-35` |
| 25 | Day2 | 캡처 방식은 어떻게 구분하는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:46-48` |
| 26 | Day2 | bind와 function은 람다와 무엇이 다른가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/listener.cpp:22-24` |
| 27 | Day2 | 템플릿 사용은 어떻게 읽는가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:30-31` |
| 28 | Day2 | optional은 무엇을 표현하는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:44-45` |
| 29 | Day2 | move와 예외는 어떻게 읽는가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_components/src/talker_component.cpp:36-36` |
| 30 | Day2 | 예측해 보라: 캡처를 빼면? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:35-35` |
| 31 | Day2 | 예측해 보라: 멤버 보관을 빼면? | `docs/ch14/CPP/R01/ch14_cpp_ws/src/ch14_basic/src/tree_broadcaster.cpp:92-94` |
| 32 | Day2 | Day 2 정리와 실습 안내 | `-` |
| 33 | Day3 | 챕터 코드를 처음부터 끝까지 읽는다 | `-` |
| 34 | Day3 | main 패턴은 어떤 순서인가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:83-83` |
| 35 | Day3 | 인자 파싱 헬퍼는 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/include/ch13_adv_profile/common.hpp:22-24` |
| 36 | Day3 | spin은 무엇을 하는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:93-93` |
| 37 | Day3 | 발행·구독·타이머 생성 패턴은? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_pub.cpp:39-42` |
| 38 | Day3 | QoS 객체는 어떻게 조립되는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:33-34` |
| 39 | Day3 | 시간 표현은 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:55-55` |
| 40 | Day3 | 파라미터 선언은 어떻게 읽는가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:25-27` |
| 41 | Day3 | override 콜백은 어떻게 읽는가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/lifecycle_talker.cpp:36-38` |
| 42 | Day3 | 컴포넌트 등록 매크로는 무엇인가? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_components/src/talker_component.cpp:58-58` |
| 43 | Day3 | 로그 매크로는 어떻게 읽는가? | `docs/ch16/CPP/R01/ch16_adv_cpp_ws/src/ch16_adv_observe_cpp/src/noisy_node.cpp:41-41` |
| 44 | Day3 | gtest 코드는 어떻게 읽는가? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/test/test_rules.cpp:19-23` |
| 45 | Day3 | 소멸자와 RAII는 무엇인가? | `docs/ch16/CPP/R01/ch16_cpp_ws/src/ch16_basic_cpp/src/listener.cpp:27-27` |
| 46 | Day3 | 예측해 보라: 이 테스트가 실패하면? | `docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/test/test_rules.cpp:26-28` |
| 47 | Day3 | 예측해 보라: 파라미터 타입을 바꾸면? | `docs/ch15/CPP/R01/ch15_cpp_ws/src/ch15_basic_cpp/src/talker.cpp:26-27` |
| 48 | Day3 | 실전 독해와 평가 안내 | `-` |
