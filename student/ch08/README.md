# CH08 C++17 센서 데이터 처리 실습
수업용 독립 콘솔 예제 17개, 학생용 데모 및 실습 가이드 2개. ROS 2/Gazebo 설치 불필요. Ubuntu 24.04 WSL2, g++ C++17. 강사가 배포 승인한 실제 SHA/폴더만 사용. 최초 준비는 수업 180분 외.
1. `CH08_STUDENT_LAB_GUIDE_KO.md`의 환경 확인 및 소스 확보 절차부터 시작.
2. 승인된 저장소에서 `student/ch08/examples`에 진입하거나 승인된 별도 examples 폴더를 사용한다. 아래 해시 목록은 원본 starter를 수정하기 전 확인한다.
3. 데모는 `CH08_STUDENT_DEMO_GUIDE_KO.md` 참조. TODO11, 제공6. E01-01 B00 rc0은 B01 완료가 아니며 다른 10개 미완성은 NOT_READY rc2.
4. 작업 사본에서만 수정하고 결과는 직접 기록. E07 위험 실행 금지. 실제 학생 PC 및 수동 실습은 미검수.
## 2026-12-14 코드 가독성 개정
정상 예제 17개는 C++17 동작 및 TODO 계약을 유지하면서 들여쓰기, 공백, 줄바꿈, 함수 본문 및 초기화 목록의 표현을 정리했습니다. 기존 승인 SHA의 파일과 혼용하지 마십시오. 강사가 공지한 개정 SHA의 README 및 데모·실습 가이드를 함께 사용하며, 기존 학생용 학습 가이드 R01(PDF/Markdown)의 파일명, 실습 블록, 명령 및 개념은 그대로 적용됩니다. 아래 해시는 개정 소스에 해당합니다. 과거 P04 관측은 역사적 증거로 유지합니다.

## 원본 starter 무결성 확인
examples 폴더에서 아래 명령을 실행한다. 하나라도 FAIL이면 진행하지 말고 강사에게 문의한다.
```bash
sha256sum -c <<'CH08_SHA256'
10bca3187bc152fe8b50b601148fc651aecc423d72bbca50acda0b895c0cfc82  e01_01_value_address.cpp
986e1e29f87852f8d30fa5907a79c708fe7ea9094553f5aca97aa71361122db2  e01_02_scope_lifetime.cpp
9cdccb4ecf93d8de65a68ce01582611ee9f6239168a4f872e8a45084045d8582  e01_03_vector_storage.cpp
0d9ba726d96610dad46af6ca86b41a0e0cfd941c47e724e5f92b2f1ab55c7fd3  e01_04_dynamic_lifetime.cpp
cc856e4e77280acbec37ef88580191b028426b7b88df0554660be7b01a125de5  e02_01_copy_reference.cpp
cbbabcf81fdc9f10cfa339553079a13b49375a196ae531b53c6df85607f15fd3  e02_02_pointer_observer.cpp
33cebd1a244a8ea4fba824fb5882839d475a9a9bd88136eca7366bef1952aea2  e03_01_raii_scope.cpp
1ae27cf634f1155f8fe6296a277539a2942cae11672f60dda452335489c9409e  e03_02_unique_owner.cpp
e37f348d83dc0943c6333c378490f86c34e5d2c2ccae0805ac45526bb92c593b  e03_03_shared_owners.cpp
9ce4deb3ad7311491eb5995afda3a377f7cbda0ffee27fe7ded483d40780b16b  e03_04_move_owner.cpp
be5ae513b2c349409d0f7ab8a0ccb8388dbf69c1e21778283b133b016700ca77  e03_05_weak_observer.cpp
aa534b09fddaf416f986728da017d552e9422f34b57add7bcfbb9d0287273960  e04_01_dispatch_compare.cpp
e99119322490b39178d2ccc4f572e3e5a529293a96d397b175c6ef359a27e390  e04_02_sensor_polymorphism.cpp
99bcf4aeefaa28b8ddd22a4e061a4a22c9675a47e49c5f2f86d3ffa5cb7e10e4  e05_01_template_clamp.cpp
50abbedef7f27edaad39637071d95f32943c3f7fa1abb43bcfe4b043f9690b5a  e06_01_stl_scan.cpp
6e56c4cd5b9b59408f35dc77d2c0496471c7299b4e78bebe59ee9d2b1fda6901  e06_02_latest_sensor_map.cpp
eca0638cacc3f1cb953d203758e988ac26e84107815db16b08ee19e2f9d19b89  e06_03_vector_reserve.cpp
CH08_SHA256
```
## 자료 사용 범위
수업용 사용은 강사의 별도 배포·권리 승인 범위에 한한다. 원본 강의 자료와 타인의 코드를 임의 재배포하지 않는다. ROS2 공식 소스는 고정 링크로 읽기만 한다. 별도 라이선스 승인 전 재배포 권한을 추정하지 않는다.
