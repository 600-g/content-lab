---
name: sniffnet-network-traffic-monitor
description: 이 스킬은 **Sniffnet**이라는 무료 오픈소스 앱으로 내 컴퓨터의 어떤 프로그램이 어느 회사·나라로 데이터를 얼마나 주고받는지 실시간으로 확인하는 방법이다.
origin: content-lab
created: 2026-11-07
grade: A
difficulty: 초급
category: 기타
ai_tools: []
sources:
  - https://www.instagram.com/p/DfaxfsDgc_i/?img_index=4&psln=Zjl1d2h4N3NncXlk
---

# 컴퓨터 네트워크 통신 감시

💡 이 스킬은 **Sniffnet**이라는 무료 오픈소스 앱으로 내 컴퓨터의 어떤 프로그램이 어느 회사·나라로 데이터를 얼마나 주고받는지 실시간으로 확인하는 방법이다.

## 이게 뭔가요?

Sniffnet은 내 컴퓨터가 지금 어디와 통신하고 있는지 실시간으로 보여주는 **무료 오픈소스 네트워크 모니터 앱**입니다. 어떤 프로그램이 어느 회사, 어느 나라로 얼마만큼의 데이터를 주고받는지를 실시간 그래프와 표로 확인할 수 있습니다. GitHub 스타 4.2만 개를 받은 프로젝트로, **Apache-2.0** 라이선스로 배포되며 윈도우·맥·리눅스를 모두 지원합니다.

이 앱은 AI 도구가 아니라 네트워크 보안·프라이버시 점검용 유틸리티입니다. 크롬, Zoom, 슬랙, 메신저 같은 프로그램이 백그라운드에서 어떤 서버로 데이터를 보내는지 눈으로 확인하고 싶을 때, 또는 특정 IP·도메인에 대한 접속을 감시하고 싶을 때 씁니다.

- 받고 보낸 데이터 양을 실시간 그래프와 합계로 표시
- 접속 상대를 도메인·회사 이름·국가(국기)로 표시
- 어떤 프로그램이 트래픽을 쓰는지 앱 아이콘별로 구분
- 설정한 사용량 초과 또는 블랙리스트 IP 접속 시 알림 발생

💰 유료 필요: 없음 (전체 기능 무료)
✅ 무료 대안: 해당 없음 — 이미 완전 무료 오픈소스 앱

## 따라하기

1. 공식 저장소(github.com/GyulyVGC/sniffnet) 또는 sniffnet.app 에서 자신의 OS(윈도우/맥/리눅스)에 맞는 설치 파일을 받습니다.
2. README가 안내하는 운영체제별 필수 구성요소(예: 패킷 캡처 드라이버)를 함께 설치합니다. 이 단계를 빠뜨리면 네트워크 어댑터를 인식하지 못합니다.
3. 앱을 실행하고 **Network adapter**(예: en0, Wi-Fi)를 선택합니다.
4. **Overview** 탭에서 실시간 수신(Incoming)·발신(Outgoing) 트래픽 그래프와 합계(예: 69 MB 중 Incoming 59 MB / Outgoing 9.7 MB)를 확인합니다.
5. 화면 하단의 세 목록을 확인합니다.
   - **Network host**: 접속 대상 도메인·회사명·국가와 사용량 (예: zoom.us - Zoom Video Communications, Inc — 5.1 MB)
   - **Service**: 사용 중인 포트/서비스 (예: https — 62 MB)
   - **Program**: 어떤 앱이 트래픽을 쓰는지 (예: Google Chrome Helper — 24 MB, Slack Helper — 18 MB)
6. 특정 연결만 보고 싶다면 상단에서 **Country / Domain / ASN / Program** 조건으로 필터링해 소스·목적지 주소, 포트, 프로토콜, 서비스, 바이트 단위로 구성된 연결 리스트를 확인합니다.
7. 알림을 쓰려면 설정에서 초당 바이트 **Threshold**(예: 100 KB/s)를 지정하거나, 감시할 IP를 블랙리스트에 등록합니다. 기준을 넘거나 블랙리스트 IP와 통신이 발생하면 "Bytes threshold exceeded", "New data exchanged from a blacklisted IP" 같은 알림이 떠서 어떤 연결이 문제인지 펼쳐 보여줍니다.

## 활용 예시

- 평소보다 데이터 사용량이 늘었다고 느낄 때 Sniffnet을 켜면 → Program 탭에서 어느 앱이 유독 많이 쓰는지 (예: Slack Helper 18 MB, Google Chrome Helper 24 MB, thunderbird 15 MB) 즉시 확인 가능
- 특정 해외 서버와의 통신이 의심될 때 → Country/Domain 필터로 github.com, amazonaws.com 같은 도메인별 연결만 걸러서 소스/목적지 포트와 바이트량까지 세부 확인 (예: 140.82.114.25:443 — https — 5.4 KB)
- 알려진 위험 IP를 블랙리스트에 등록해두면 → 해당 IP와 새 통신이 발생하는 즉시 알림 (예: 8.8.8.8(dns.google - Google LLC)로부터 데이터 수신 시 "blacklisted IP" 알림)

## 주의사항

- 네트워크 캡처 기능을 쓰려면 OS별 패킷 캡처 드라이버가 필요하므로 README의 필수 구성요소 설치를 건너뛰면 어댑터가 아예 안 잡힙니다.
- VPN이나 가상머신처럼 네트워크 어댑터가 여러 개인 환경에서는 올바른 어댑터를 선택해야 트래픽이 정확히 집계됩니다.

## 출처

- [https://www.instagram.com/p/DfaxfsDgc_i/?img_index=4&psln=Zjl1d2h4N3NncXlk](https://www.instagram.com/p/DfaxfsDgc_i/?img_index=4&psln=Zjl1d2h4N3NncXlk)
