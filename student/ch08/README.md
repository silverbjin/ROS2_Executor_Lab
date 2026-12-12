# CH08 C++17 센서 데이터 처리 실습
수업용 독립 콘솔 예제 17개, 학생용 데모 및 실습 가이드 2개. ROS 2/Gazebo 설치 불필요. Ubuntu 24.04 WSL2, g++ C++17. 강사가 배포 승인한 실제 SHA/폴더만 사용. 최초 준비는 수업 180분 외.
1. `CH08_STUDENT_LAB_GUIDE_KO.md`의 환경 확인 및 소스 확보 절차부터 시작.
2. 승인된 저장소에서 `student/ch08/examples`에 진입하거나 승인된 별도 examples 폴더를 사용한다. 아래 해시 목록은 원본 starter를 수정하기 전 확인한다.
3. 데모는 `CH08_STUDENT_DEMO_GUIDE_KO.md` 참조. TODO11, 제공6. E01-01 B00 rc0은 B01 완료가 아니며 다른 10개 미완성은 NOT_READY rc2.
4. 작업 사본에서만 수정하고 결과는 직접 기록. E07 위험 실행 금지. 실제 학생 PC 및 수동 실습은 미검수.
## 원본 starter 무결성 확인
examples 폴더에서 아래 명령을 실행한다. 하나라도 FAIL이면 진행하지 말고 강사에게 문의한다.
```bash
sha256sum -c <<'CH08_SHA256'
673857784e67c51e1bf4f44c37320aee4487f198cd9d445dabe2bd710abdcf1f  e01_01_value_address.cpp
580f2f2d4a70624bc05906febe22ed49d8f250e52e738b65ebe740197ad92597  e01_02_scope_lifetime.cpp
893512530df3bf135dfc4e0df42e4be7fbcdf00daf3ecc3b61984b3b10b05965  e01_03_vector_storage.cpp
35168bfe3568b779f6529b885c34c147a365de8cd3f204ae16560a2d10675fb5  e01_04_dynamic_lifetime.cpp
6e43313cae915c4ff453fab5ec72579583038fa15f99577bd2b4cf8c5232e619  e02_01_copy_reference.cpp
000343e90def5070d1c2e21260f83d2d8fd08a078adc4e5561004fc79fa57985  e02_02_pointer_observer.cpp
983ec989225dd21292bfdb1c1a803c3e14e4cc9f0e9f9f4089f70aa48a578015  e03_01_raii_scope.cpp
3630e9955745022c6fc552a38450bcae7d84537f1b13f7cb17e4189e1e3bf3c1  e03_02_unique_owner.cpp
0ece7a19ac1f5b647a88cfe06a784f0139f3f92884d2dccb1d59107efe9250b6  e03_03_shared_owners.cpp
05118f6597f9c0b4d0e133416687355007ea22901463a3731ea455db6449d143  e03_04_move_owner.cpp
05e8cca7632ba3fa211a4597df07c9db08742df4c214defc174dbe8db271ff19  e03_05_weak_observer.cpp
33003a47532534b9027ad413dbaebe261fd5efa718967470186eb2294a13514e  e04_01_dispatch_compare.cpp
83143ffd218a9f3c28cf6146b3ad6b9eeaeb5c5aeedfdfe4cf942b426746a3c2  e04_02_sensor_polymorphism.cpp
5120f6cd43cc24d3b7efe525769fda821b77003e61cc7c7768babbde804aae42  e05_01_template_clamp.cpp
125d1b26dec4479d34f78b349b423455627937408d79cf72fd2c262c7f26e702  e06_01_stl_scan.cpp
e8a43105d6966a47bec77120ddf4dc23828ecf42911329215a19ddc0a9444d03  e06_02_latest_sensor_map.cpp
210bd032df2e58ffb95595fafb172da788f37c7fec930ba6c60675deb8d6202f  e06_03_vector_reserve.cpp
CH08_SHA256
```
## 자료 사용 범위
수업용 사용은 강사의 별도 배포·권리 승인 범위에 한한다. 원본 강의 자료와 타인의 코드를 임의 재배포하지 않는다. ROS2 공식 소스는 고정 링크로 읽기만 한다. 별도 라이선스 승인 전 재배포 권한을 추정하지 않는다.
