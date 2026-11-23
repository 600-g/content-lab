---
name: voicebox-local-voice-clone-tts
description: Voicebox와 VoiceStudio로 내 컴퓨터에서 무료로 목소리를 복제하고 AI 음성을 생성하는 로컬 보이스 스튜디오 가이드. 받아쓰기, 영상 더빙, 오디오북 제작까지 구독료 없이 처리한다.
origin: content-lab
created: 2026-10-29
grade: A
difficulty: 초급
category: 콘텐츠
ai_tools: ["도구무관"]
sources:
  - https://moodmode.ai/column/voicebox-local-ai-voice-tools?fbclid=PAVERFWAVQJz9leHRuA2FlbQIxMABwZG9mAmZkaWQWURNxS6OH-35utFzeSJzzDy-XaWzxpHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwUHyU4wHmFHbPPziC47IAdE9K8-TYqu-lv_XF_OOv4ZUjaAV7ZrCHGElmq3_aem_6ZJsx3d3m5xJbyH7CfNUJw
  - https://sdk-kim-builds.com/guides/voicestudio-free-voice-cloning/?utm_source=instagram&utm_medium=dm&utm_campaign=voicestudio-free-voice-cloning&utm_content=sdk_kim_builds&fbclid=PAVERFWAVWO59leHRuA2FlbQIxMABwZG9mAmZkaWQWURivSuHAdoRZtOnrx5XT0I28Kq9Cs3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpzyGZkUQcBpus0PzHSL05cglhhsGxaGaVWv-QL3FrNgYkCstcWli3iZJGE_R_aem_bUyf8BjETEdrccjLCpT4iw
originals:
  - voicebox-local-voice-clone-tts | 보이스박스로 목소리 복제하기 | https://moodmode.ai/column/voicebox-local-ai-voice-tools?fbclid=PAVERFWAVQJz9leHRuA2FlbQIxMABwZG9mAmZkaWQWURNxS6OH-35utFzeSJzzDy-XaWzxpHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwUHyU4wHmFHbPPziC47IAdE9K8-TYqu-lv_XF_OOv4ZUjaAV7ZrCHGElmq3_aem_6ZJsx3d3m5xJbyH7CfNUJw
  - voicestudio-free-voice-cloning | 내 컴퓨터에서 목소리 복제 | https://sdk-kim-builds.com/guides/voicestudio-free-voice-cloning/?utm_source=instagram&utm_medium=dm&utm_campaign=voicestudio-free-voice-cloning&utm_content=sdk_kim_builds&fbclid=PAVERFWAVWO59leHRuA2FlbQIxMABwZG9mAmZkaWQWURivSuHAdoRZtOnrx5XT0I28Kq9Cs3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpzyGZkUQcBpus0PzHSL05cglhhsGxaGaVWv-QL3FrNgYkCstcWli3iZJGE_R_aem_bUyf8BjETEdrccjLCpT4iw
---

# 로컬 앱으로 목소리 복제하기

## 이게 뭔가요?

일레븐랩스 같은 클라우드 목소리 AI는 매달 구독료를 내야 하고, 많이 쓸수록 크레딧이 빨리 닳아 요금제를 올리게 되는 구조입니다. **Voicebox**와 **VoiceStudio**는 이 문제를 내 컴퓨터 안에서 전부 해결하는 오픈소스 로컬 보이스 스튜디오입니다. 서버를 거치지 않는 100% 로컬 처리 방식이라 계정 가입도, API 키도, 월 결제도 필요 없습니다. 둘 다 공개 직후 깃허브에서 폭발적인 관심을 받았는데, Voicebox는 별 5만 9천 개, VoiceStudio는 별 7만 7천 개(2026년 10월 20일 기준, 한 주에만 1.6만 개 증가)를 기록했습니다.

| 항목 | 로컬 앱(Voicebox·VoiceStudio) | 일반 유료 서비스 |
|---|---|---|
| 가격 | 완전 무료 | 월 구독료(개인 요금제 기준 월 8천 원~13만 원) |
| 계정 가입 | 필요 없음 | 필수 |
| 내 목소리 데이터 | 내 컴퓨터에만 저장 | 회사 서버로 전송 |
| 인터넷 연결 | 최초 모델 다운로드 때만 | 항상 필요 |

두 앱이 할 수 있는 일은 겹치면서도 각자 강점이 다릅니다.

- **AI 음성 생성 / 음성 디자인**: 글을 입력하면 자연스러운 목소리로 읽어주거나, 성별·나이·음높이 같은 특징을 골라 새 목소리를 만듦
- **목소리 복제**: 몇 초~20초짜리 녹음만 있으면 내 목소리를 그대로 복제
- **받아쓰기(말로 타이핑)**: 키보드 대신 말하면 어떤 앱에든 글자가 입력됨
- **영상 더빙**: 영상 속 말을 다른 나라 말로 바꿔 읽음 (VoiceStudio)
- **오디오북 제작**: 책 한 권 분량을 통째로 소리로 변환 (VoiceStudio)
- **스토리즈·캡처**: 타임라인에 여러 목소리를 배치해 대화형 콘텐츠를 만들고, 받아쓴 음성을 원본+텍스트 세트로 자동 보관 (Voicebox)

Voicebox는 한국어 포함 23개 언어, VoiceStudio는 기본 모델 기준 646개 언어(한국어 포함)를 지원합니다. 컴퓨터가 직접 처리하기 때문에 사양에 따라 속도 차이가 나는데, 최신 맥북(M1 이상)이나 NVIDIA 그래픽카드가 있는 PC라면 쾌적하고, 느리다고 고장난 게 아닙니다.

💰 유료 필요: 없음 (완전 무료, 오픈소스)
✅ 무료 대안: 두 앱 자체가 일레븐랩스 같은 유료 구독 서비스를 대체하는 무료 대안입니다

## 따라하기

어떤 앱을 언제 쓰나

| 상황 | 추천 앱 |
|---|---|
| 한국어 발음 품질을 최우선으로, 보이스 프로필에 '캐릭터 성격(Personality)'을 입혀 말투까지 다듬고 싶을 때 | Voicebox |
| 영상 더빙이나 오디오북까지 한 앱에서 끝내고, 646개 언어로 폭넓게 쓰고 싶을 때 | VoiceStudio |
| 둘 다 완전 무료 로컬 실행이면 충분할 때 | 설치가 더 간단한 쪽부터 — 둘 다 5~10분 내 설치 가능 |

### Voicebox 설치 및 사용

1. 설치(5분 컷)
   - Mac: 애플 실리콘(M1~M4) 또는 인텔 맥 / Windows: 10 이상(NVIDIA 있으면 훨씬 빠름) / 저장 공간 5GB 이상
   - 공식 사이트(https://voicebox.sh/download) 접속 → 내 컴퓨터에 맞는 버전 다운로드 → 설치 → 첫 실행 시 AI 모델 다운로드(이때만 인터넷 필요, 이후 오프라인 작동)

2. 보이스 프로필 만들기(시작 전 필수) — 모델만 골라서는 음성 생성이 안 되고, 반드시 프로필을 먼저 만들어야 모든 기능을 쓸 수 있습니다.
   - 왼쪽 메뉴 **Voices 탭** → **Create Voice** 클릭
   - **Built-in voice**(녹음 불필요, 미리 준비된 목소리) 또는 **Clone from audio**(내 녹음으로 복제) 중 선택
   - 이름 입력 후 **Create Profile** 클릭
   - 한국어로 가장 빠르게 시작하려면 엔진을 **Qwen CustomVoice**로 바꾸면 한국어 Built-in 목소리 Sohee(여성, ko)가 나옵니다. 다만 가능하면 본인 목소리로 복제하는 쪽이 퀄리티가 제일 좋습니다
   - **Personality** 필드에 "차분하고 신뢰감 있는 뉴스 앵커"처럼 적으면 대본을 그 캐릭터 말투로 자동 리라이트(Compose)하는 기능이 활성화됩니다. 비워두면 이 기능은 숨겨집니다

3. AI 음성 생성 — 텍스트 입력 → 보이스 프로필 선택 → TTS 모델 선택 → 생성 버튼
   - 한국어 음성 생성: **Qwen3-TTS 1.7B**(발음이 가장 자연스러움)
   - 내 목소리로 생성: **Qwen CustomVoice 1.7B**(복제 특화)
   - 모델 이름 뒤 숫자(1.7B, 0.6B)는 크기 — 클수록 품질, 작을수록 속도. 느린 컴퓨터는 0.6B나 Kokoro 82M부터

4. 목소리 복제 — 보이스 프로필 생성 메뉴에서 녹음 파일 업로드(또는 바로 녹음) → 프로필 저장. 한국어 포함 23개 언어, 웃음·한숨 같은 감정 표현 태그도 지원

5. 받아쓰기 — 설정에서 글로벌 단축키 확인/변경 → 카톡·메모장·문서 등 아무 앱에서나 단축키 누르고 말하기 → 자동 입력

6. 캡처(Captures) — 받아쓰기·녹음한 모든 음성이 원본 오디오+텍스트 세트로 자동 저장. 잘못 변환된 텍스트 수정, "음·어" 말버릇 자동 정리, 클릭 한 번으로 복제용 샘플 등록, 복제된 목소리로 재생도 가능

7. 스토리즈(Stories) — 영상 편집 프로그램처럼 타임라인에 음성을 배치하고 여러 목소리를 섞어 대화형 콘텐츠 제작. 긴 대본을 붙여넣으면 최대 5만 자까지 자동으로 나눠 생성

8. 이펙트 — 피치·리버브·딜레이 등 8종 효과, 로봇 목소리·라디오 목소리 같은 원클릭 프리셋 내장

### VoiceStudio 설치 및 사용

1. 내 컴퓨터가 돌아가는지 확인

| 컴퓨터 | 결과 |
|---|---|
| M1 이후 맥(macOS 13.3 이상) | 됩니다. 그래픽 가속 자동 |
| 엔비디아 그래픽카드 있는 윈도 PC | 됩니다. 그래픽 메모리 6GB 이상이면 가장 빠름 |
| 엔비디아 그래픽카드가 없는 윈도 PC(AMD·내장 그래픽 포함) | 되지만 느림 |
| 인텔 맥 | 앱 화면만 뜨고 실제 생성은 안 됨 |

저장 공간은 10GB 정도 필요합니다.

2. 설치 파일 다운로드 — 공식 다운로드 페이지에서 받습니다.

```
https://voicestudio.sh/download
```

맥은 `mac-arm64.dmg`, 윈도는 `win-x64.exe` 파일을 받습니다.

3. 맥에서 보안 경고가 뜨면 — '확인되지 않은 개발자' 경고 시 응용 프로그램 폴더에서 오른쪽 클릭 → 열기. macOS 15 이후는 시스템 설정 → 개인정보 보호 및 보안에서 '그래도 열기'

4. 처음 실행 시 모델 설치를 기다린다 — 필요한 프로그램을 앱이 자동으로 내려받고, 안내가 뜨면 목소리 모델(수 GB)을 설치. 첫 생성은 느리고 두 번째부터 빨라짐

5. (선택) 코딩 도구에게 설치를 맡긴다 — 클로드 코드나 커서를 쓴다면 아래 프롬프트를 그대로 입력

```
Install the VoiceStudio Electron app on this device and verify it works, following
https://github.com/debpalash/VoiceStudio/blob/main/docs/install/agent.md
```

6. 쓰기 전에 라이선스를 확인한다 — **돈 받는 일에는 기본 목소리 모델을 쓸 수 없습니다.** 앱 자체는 AGPL-3.0이라 무료·상업적 사용이 가능하지만, 기본 탑재 목소리 모델(OmniVoice)은 학습 데이터 제약으로 비상업용 라이선스입니다. 광고나 외주 더빙에 쓰려면 앱의 모델 카탈로그 화면에서 모델별 라이선스를 직접 확인해야 하며, 공식 문서도 아직 상업 사용을 검토·승인한 모델은 없다고 적고 있습니다. 금지는 아니니 모델마다 약관을 확인하세요

7. 음성 디자인 — 성별·나이·음높이 같은 특징을 골라 새 목소리 생성. 기본 모델은 '차분한' 같은 자유 묘사까지는 반영하지 못함

8. 영상 더빙 — 영상 속 말을 다른 언어로 바꿔 읽음. 오디오북 — 책 한 권 분량 원고를 통째로 오디오로 변환

## 활용 예시

| 활용 예시 | 사용 앱 / 기능 |
|---|---|
| 유튜브·릴스 나레이션 제작 | Voicebox 목소리 복제 + 스토리즈 |
| 얼굴 없는 채널 운영 | Voicebox AI 음성 생성 |
| 블로그 글 초안 말로 쓰기 | Voicebox 받아쓰기 |
| 회의·아이디어 음성 메모 | Voicebox 받아쓰기 + 캡처 |
| 팟캐스트 대화 콘텐츠 | Voicebox 목소리 복제 + 스토리즈 |
| 외국어 콘텐츠 더빙(23개 언어) | Voicebox 다국어 음성 생성 |
| 유튜브 영상 외국어 더빙(한국어→영어 등) | VoiceStudio 영상 더빙 |
| 책·원고 전체를 오디오북으로 변환 | VoiceStudio 오디오북 |
| 성별·나이·음높이를 지정한 새 목소리 제작 | VoiceStudio 음성 디자인 |

## 주의사항

- 목소리 복제는 반드시 본인 또는 동의받은 사람의 목소리만 사용해야 하며, 타인 목소리를 무단으로 복제해 사용하면 법적 문제가 될 수 있습니다. 두 앱과 모델 약관 모두 무단 복제·사칭을 금지합니다
- VoiceStudio는 기본 목소리 모델(OmniVoice)이 비상업용 라이선스이므로, 광고나 외주 더빙처럼 돈을 받는 작업에 쓰려면 모델 카탈로그에서 라이선스를 반드시 확인하세요. Voicebox는 완전 무료·오픈소스로 이런 제약이 명시되어 있지 않습니다
- 인텔 맥에서는 VoiceStudio 앱 화면만 뜨고 실제 음성 생성은 되지 않습니다
- 음성 생성이 느리면 더 작은 모델(0.6B, Kokoro 82M 등)로 바꾸면 속도가 빨라집니다. 애플 실리콘 맥은 최적화가 잘 되어 4~5배 빠르게 작동합니다
- 인터넷은 최초 모델 다운로드 때만 필요하고, 이후엔 오프라인에서도 모든 기능이 작동합니다. 모든 데이터는 내 컴퓨터에만 저장되고 외부 서버로 전송되지 않습니다
- 아직 둘 다 Mac·Windows 데스크톱 전용이며, 스마트폰에서는 쓸 수 없습니다
- 처음이라면 목소리 복제 하나만 먼저 해보는 것을 권장합니다. 영상 더빙·오디오북은 설치와 기본 사용에 익숙해진 다음 시도하는 게 안전합니다
- Qwen 계열 모델이 한국어를 잘 지원하지만 모델마다 품질 편차가 있으니, 같은 문장을 여러 모델로 생성해 직접 비교해보는 걸 추천합니다

## 출처

- [https://moodmode.ai/column/voicebox-local-ai-voice-tools?fbclid=PAVERFWAVQJz9leHRuA2FlbQIxMABwZG9mAmZkaWQWURNxS6OH-35utFzeSJzzDy-XaWzxpHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwUHyU4wHmFHbPPziC47IAdE9K8-TYqu-lv_XF_OOv4ZUjaAV7ZrCHGElmq3_aem_6ZJsx3d3m5xJbyH7CfNUJw](https://moodmode.ai/column/voicebox-local-ai-voice-tools?fbclid=PAVERFWAVQJz9leHRuA2FlbQIxMABwZG9mAmZkaWQWURNxS6OH-35utFzeSJzzDy-XaWzxpHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwUHyU4wHmFHbPPziC47IAdE9K8-TYqu-lv_XF_OOv4ZUjaAV7ZrCHGElmq3_aem_6ZJsx3d3m5xJbyH7CfNUJw)
- [https://sdk-kim-builds.com/guides/voicestudio-free-voice-cloning/?utm_source=instagram&utm_medium=dm&utm_campaign=voicestudio-free-voice-cloning&utm_content=sdk_kim_builds&fbclid=PAVERFWAVWO59leHRuA2FlbQIxMABwZG9mAmZkaWQWURivSuHAdoRZtOnrx5XT0I28Kq9Cs3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpzyGZkUQcBpus0PzHSL05cglhhsGxaGaVWv-QL3FrNgYkCstcWli3iZJGE_R_aem_bUyf8BjETEdrccjLCpT4iw](https://sdk-kim-builds.com/guides/voicestudio-free-voice-cloning/?utm_source=instagram&utm_medium=dm&utm_campaign=voicestudio-free-voice-cloning&utm_content=sdk_kim_builds&fbclid=PAVERFWAVWO59leHRuA2FlbQIxMABwZG9mAmZkaWQWURivSuHAdoRZtOnrx5XT0I28Kq9Cs3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpzyGZkUQcBpus0PzHSL05cglhhsGxaGaVWv-QL3FrNgYkCstcWli3iZJGE_R_aem_bUyf8BjETEdrccjLCpT4iw)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 보이스박스로 목소리 복제하기 | `voicebox-local-voice-clone-tts` | [moodmode.ai](https://moodmode.ai/column/voicebox-local-ai-voice-tools?fbclid=PAVERFWAVQJz9leHRuA2FlbQIxMABwZG9mAmZkaWQWURNxS6OH-35utFzeSJzzDy-XaWzxpHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwUHyU4wHmFHbPPziC47IAdE9K8-TYqu-lv_XF_OOv4ZUjaAV7ZrCHGElmq3_aem_6ZJsx3d3m5xJbyH7CfNUJw) |
| 내 컴퓨터에서 목소리 복제 | `voicestudio-free-voice-cloning` | [sdk-kim-builds.com](https://sdk-kim-builds.com/guides/voicestudio-free-voice-cloning/?utm_source=instagram&utm_medium=dm&utm_campaign=voicestudio-free-voice-cloning&utm_content=sdk_kim_builds&fbclid=PAVERFWAVWO59leHRuA2FlbQIxMABwZG9mAmZkaWQWURivSuHAdoRZtOnrx5XT0I28Kq9Cs3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpzyGZkUQcBpus0PzHSL05cglhhsGxaGaVWv-QL3FrNgYkCstcWli3iZJGE_R_aem_bUyf8BjETEdrccjLCpT4iw) |
