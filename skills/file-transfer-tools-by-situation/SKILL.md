---
name: file-transfer-tools-by-situation
description: 이 스킬은 아이폰 4K 영상처럼 큰 파일을 카톡·메일 없이 상황별로 고른 **무료 오픈소스 도구**(LocalSend·PairDrop·croc·Syncthing)로 빠르게 전송하는 스킬입니다.
origin: content-lab
created: 2026-11-09
grade: A
difficulty: 초급
category: 업무
ai_tools: ["도구무관"]
sources:
  - https://www.instagram.com/reel/DfhLObZgiCl/?psln=NXFqczFvcnRrNGt1
---

# 상황별 파일전송 도구 고르기

💡 이 스킬은 아이폰 4K 영상처럼 큰 파일을 카톡·메일 없이 상황별로 고른 **무료 오픈소스 도구**(LocalSend·PairDrop·croc·Syncthing)로 빠르게 전송하는 스킬입니다.

## 이게 뭔가요?
아이폰으로 찍은 영상(특히 4K 고화질 영상)을 노트북으로 옮길 때 카카오톡은 화질을 압축하고, 메일은 용량 제한에 걸립니다. 이 스킬은 **깃허브에 무료로 공개된 오픈소스 파일 전송 도구 4종**을 상황별로 골라 쓰는 방법을 정리한 것입니다. 전부 설치·사용에 비용이 들지 않는 완전 무료 도구이며, 일부는 회원가입조차 필요 없습니다.

소개하는 도구는 다음 4가지입니다.
- **LocalSend** — 같은 와이파이에 있는 기기 사이에서 빠르게 전송
- **PairDrop** — 설치 없이 브라우저만 열면 바로
- **croc** — 멀리 있는 친구에게 짧은 암호 하나로
- **Syncthing** — 두 컴퓨터의 폴더를 항상 똑같이 유지

✅ 무료 대안: 네 도구 모두 완전 무료, 구독·결제 없음

## 따라하기

### 상황 1 — 같은 공간, 같은 와이파이: LocalSend
1. 앱스토어(iOS) 또는 구글 플레이(Android)에서 `LocalSend` 검색 후 설치. 윈도우·맥은 GitHub 릴리스에서 다운로드.
   - GitHub: `github.com/localsend/localsend` (★9.7만, 2025년 11월 8일 기준)
2. 보낼 기기와 받을 기기를 **같은 와이파이**에 연결.
3. 앱을 열면 같은 네트워크에 있는 다른 기기 이름이 자동으로 뜸.
4. 보낼 파일을 선택하고 상대 기기 이름을 누르면 전송 시작.
   - 파일이 외부 서버를 거치지 않고 와이파이 안에서만 오가기 때문에 빠르고, 4K 영상처럼 큰 파일도 압축 없이 원본 그대로 전달됨.

### 상황 2 — 설치가 귀찮을 때: PairDrop
1. 보낼 기기와 받을 기기 둘 다에서 브라우저로 `pairdrop.net` 접속 (설치 불필요).
   - GitHub: `github.com/schlagmichdoch/PairDrop` (★1.1만)
2. 같은 와이파이에 있으면 두 기기가 서로 자동으로 표시됨.
3. 상대 기기를 눌러 파일을 전송.

### 상황 3 — 멀리 있는 친구에게: croc
1. 보내는 사람이 croc으로 전송을 시작하면 짧은 암호가 하나 생성됨 (예: `anita-price-quick`).
   - GitHub: `github.com/schollz/croc` (★4만)
2. 그 암호를 받는 사람에게 메시지(카톡 등)로 전달.
3. 받는 사람이 그 암호를 입력하면 바로 전송 시작. 회원가입, 이메일, 비밀번호, 휴대폰 인증 전부 불필요.
4. 전송 중 끊겨도 이어받기(resume)가 되기 때문에 처음부터 다시 받을 필요가 없음.

### 상황 4 — 폴더를 항상 똑같이 맞춰두고 싶을 때: Syncthing
1. 두 컴퓨터(예: 노트북, 집 컴퓨터) 각각에 Syncthing을 설치.
   - GitHub: `github.com/syncthing/syncthing` (★9만)
2. 두 기기에서 동기화할 폴더를 지정.
3. 이후 한쪽 폴더에 파일을 넣으면 다른 쪽 폴더에 자동으로 똑같이 생김. 매번 수동으로 전송할 필요 없이 폴더 자체가 항상 동기화됨.

### 상황별 선택 요약
- 옆에 있으면 → **LocalSend**
- 멀리 있으면 → **croc**
- 계속 맞춰두고 싶으면 → **Syncthing**

## 활용 예시
- 아이폰으로 4K 영상을 찍고 집에 와서 노트북으로 편집하려는 상황 → 같은 와이파이에서 LocalSend로 전송하면 카톡처럼 화질이 깨지지 않고 원본 그대로 넘어감.
- 다른 지역에 있는 친구에게 큰 용량 파일을 보내야 하는데 클라우드 업로드가 느릴 때 → croc으로 암호를 생성해서 카톡으로 암호만 전달하면 끝.
- 집 컴퓨터와 노트북에 작업 폴더를 늘 같은 상태로 유지하고 싶을 때 → 양쪽에 Syncthing을 설치해두면 USB나 클라우드 업로드 없이 자동으로 동기화됨.

## 주의사항
- LocalSend와 PairDrop은 **같은 와이파이 네트워크**에 있어야 작동. 서로 다른 네트워크(예: 분리된 핫스팟)에 있으면 기기가 보이지 않을 수 있음.
- croc의 암호는 1회성 전송용이라 전송이 끝나면 재사용할 수 없음.
- Syncthing은 상시 백그라운드로 동작하므로 두 컴퓨터가 모두 켜져 있고 네트워크에 연결돼 있어야 동기화가 일어남.
- 본문의 GitHub 별 수는 2025년 11월 8일 확인 기준이며 계속 올라가는 수치임.

## 출처

- [https://www.instagram.com/reel/DfhLObZgiCl/?psln=NXFqczFvcnRrNGt1](https://www.instagram.com/reel/DfhLObZgiCl/?psln=NXFqczFvcnRrNGt1)
