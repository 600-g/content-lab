---
name: free-github-alternatives-paid-apps
description: 비싼 유료 앱(힉스필드, 일레븐랩스, 셈러시, 노션, 위스퍼 플로우, 룸) 대신 쓸 수 있는 **깃허브 오픈소스 무료 앱 6가지**를 비교하고, 그중 **컴피UI**와 **보이스 스튜디오**의 설치·첫 사용법을 그대로 정리한 스킬입니다.
origin: content-lab
created: 2026-11-13
grade: A
difficulty: 중급
category: 기타
ai_tools: ["ComfyUI"]
sources:
  - https://dasikyeo.com/guides/free-github-alternatives-6?fbclid=PAVERFWAVj3bhleHRuA2FlbQIxMABwZG9mAmZkaWQWUSLPhUDtO3jVoM9PnEcYseJA-J7-53NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_0HEx_VOCYOQMQR66eTegwH0ocUN_Zy5kXYhxpLZmTbkLJPWqPMyoTtlR-R_aem_e_S8tkFEDBkk4ASiolRScA
---

# 유료 앱 깃허브 무료 앱 교체

💡 비싼 유료 앱(힉스필드, 일레븐랩스, 셈러시, 노션, 위스퍼 플로우, 룸) 대신 쓸 수 있는 **깃허브 오픈소스 무료 앱 6가지**를 비교하고, 그중 **컴피UI**와 **보이스 스튜디오**의 설치·첫 사용법을 그대로 정리한 스킬입니다.

## 이게 뭔가요?

비싼 유료 SaaS 앱 대신 깃허브에 코드가 공개된 **오픈소스 무료 앱**으로 같은 작업을 할 수 있다는 걸 정리한 가이드입니다. 개발자가 아니어도 대부분 설치 파일을 받아 일반 앱처럼 깔면 됩니다.

6개 모두 아래 표로 비교됩니다 (깃허브 별 수는 2026년 11월 13일 기준).

| 유료 앱 | 무료 대안 | 하는 일 | 깃허브 별 | 라이선스 |
|---|---|---|---|---|
| 힉스필드 | 컴피UI(ComfyUI) | AI 이미지·영상 만들기 | 약 14.6만 | GPL-3.0 |
| 일레븐랩스 | 보이스 스튜디오(VoiceStudio) | 목소리 복제·설계 | 약 10.9만 | AGPL-3.0 |
| 셈러시 | 오픈 SEO(OpenSEO) | 순위 추적·백링크·사이트 점검 | 약 2.7만 | MIT |
| 노션 | 앱플로위(AppFlowy) | 노트·문서·위키 | 약 7.9만 | AGPL-3.0 |
| 위스퍼 플로우 | 오픈 위스퍼(OpenWhispr) | 말로 받아쓰기 | 약 1.1만 | MIT |
| 룸 | 캡(Cap) | 화면 녹화·공유 링크 | 약 2.5만 | AGPL-3.0(일부 MIT) |

알아 둘 것은 두 가지입니다.

- **앱은 무료지만 비용이 0원이 아닌 것도 있습니다.** 오픈 SEO는 SEO 데이터를 DataForSEO에서 받아 오기 때문에 쓴 만큼 사용료가 나갑니다. 캡은 개인용만 무료입니다. 💰 유료 필요: 오픈 SEO(DataForSEO 사용료), 캡(상업용 라이선스) / ✅ 무료 대안: 개인용·비상업 사용은 전부 무료로 가능
- **AI를 내 컴퓨터에서 돌리는 앱은 컴퓨터 성능을 탑니다.** 컴피UI와 보이스 스튜디오는 그래픽카드가 있으면 빠르고, 없으면 느리게 돌아갑니다.

원본 기사는 1~2번(컴피UI, 보이스 스튜디오)까지만 공개되어 있고, 3~6번(오픈 SEO·앱플로위·오픈 위스퍼·캡)은 사이트에 이메일을 남겨야 열리는 잠긴 콘텐츠입니다. 아래 따라하기는 공개된 두 개 기준입니다.

## 따라하기

### 1. 힉스필드 대신 컴피UI

컴피UI는 이미지·영상 AI 모델을 내 컴퓨터에서 돌리는 앱입니다. 모델을 블록처럼 선으로 이어 작업 순서를 만들고, 만들 때마다 크레딧이 빠지지 않습니다.

1. **받는 곳** — 처음이라면 데스크톱 앱을 받습니다. README가 새 사용자에게 가장 쉬운 방법으로 꼽은 것이고, 윈도우와 맥용이 있습니다. (comfy.org/download)
2. 윈도우 포터블 판도 있습니다. 그래픽카드에 맞는 파일(엔비디아 20 시리즈 이상은 `ComfyUI_windows_portable_nvidia.7z`)을 받아 7-Zip으로 풀어 실행합니다.
3. **첫 이미지 만들기** — 모델 파일(`.safetensors`)을 받아 `ComfyUI\models\checkpoints` 폴더에 넣습니다.
4. 화면에서 모델 블록에 그 파일을 고르고, 프롬프트 블록에 만들고 싶은 장면을 적습니다.
5. Run을 누르면 저장 블록에 결과가 나옵니다.

README 기준으로 이미지(SDXL, Flux 등), 이미지 편집, 영상(Wan 2.2, LTX-Video 등), 오디오 모델까지 돌릴 수 있습니다. 일부 유료 API 블록(파트너 노드)은 돈이 듭니다. 실행할 때 `--offline`을 붙이면 유료 API 블록이 꺼지고 나머지는 오프라인으로 돌아갑니다.

그래픽카드가 없으면 CPU로도 돌릴 수 있지만 오래 걸립니다. 직접 돌릴 장비가 없는 사람을 위한 유료 클라우드 판(Comfy Cloud)도 따로 있습니다.

### 2. 일레븐랩스 대신 보이스 스튜디오

보이스 스튜디오는 목소리 복제, 목소리 설계, 영상 더빙, 받아쓰기를 내 컴퓨터에서 하는 앱입니다. README 기준으로 무료 앱은 계정 없이 내 장비에서 돌아가고, 모델을 받기 전에 먼저 물어봅니다.

1. **받는 곳(윈도우)** — 파워셸(PowerShell)을 열고 아래 한 줄을 붙여 넣습니다. 깃허브 Releases 페이지의 EXE 파일로 깔아도 됩니다.

```
irm https://voicestudio.sh/install.ps1 | iex
```

2. **받는 곳(맥)** — 터미널에 아래 한 줄을 붙여 넣습니다. DMG 파일로 깔아도 됩니다.

```
curl -fsSL https://voicestudio.sh/install | sh
```

3. **목소리 복제하기** — 깨끗하게 녹음한 내 목소리 파일을 올리고, 읽힐 문장을 적은 뒤 합성(Synthesize audio)을 누릅니다.
4. **목소리 설계하기** — 목소리를 말로 설명하면 그런 목소리를 새로 만듭니다. 예를 들어 "낮은 톤의 중년 남성 내레이터"처럼 적거나, 준비된 출발점(내레이터, 뉴스 앵커 등)에서 골라 다듬습니다.

README는 목소리 주인의 허락을 받은 경우에만 복제하라고 적어 두었습니다. 남의 목소리를 허락 없이 복제하거나 사칭하는 데 쓰는 것은 금지입니다.

### 3~6. 오픈 SEO · 앱플로위 · 오픈 위스퍼 · 캡

원본 기사에서 이 4개는 이메일을 남겨야 열리는 잠긴 콘텐츠로, 하는 일만 표로 공개되어 있습니다(오픈 SEO: 순위 추적·백링크·사이트 점검 / 앱플로위: 노트·문서·위키 / 오픈 위스퍼: 말로 받아쓰기 / 캡: 화면 녹화·공유 링크). 받는 곳과 첫 사용법 원문은 원본 사이트에서 이메일을 등록해야 확인할 수 있습니다.

## 활용 예시

- 유료 이미지·영상 생성 크레딧을 아끼고 싶을 때 → 컴피UI 데스크톱 앱을 설치하고 `.safetensors` 모델을 `checkpoints` 폴더에 넣은 뒤 프롬프트 블록에 장면을 적고 Run → 오른쪽에 결과 이미지가 나옴
- 내 목소리로 나레이션을 만들고 싶을 때 → 보이스 스튜디오 설치 후 내 목소리 샘플을 올리고 읽힐 문장을 입력, 합성(Synthesize audio) 클릭 → 내 목소리로 읽은 오디오 파일 생성
- 원하는 톤의 목소리가 없을 때 → "낮은 톤의 중년 남성 내레이터"처럼 글로 설명 → 조건에 맞는 새 목소리 샘플이 여러 개 생성되어 그중 골라 다듬음

## 주의사항

- 오픈 SEO는 DataForSEO 사용료가 쓴 만큼 들고, 캡은 개인용만 무료라서 상업적으로 쓰려면 라이선스 비용이 발생합니다.
- 컴피UI·보이스 스튜디오는 그래픽카드가 없으면 CPU로 돌아가 속도가 크게 느려집니다. 직접 돌릴 장비가 없다면 Comfy Cloud 같은 유료 클라우드 판을 고려해야 합니다.
- 보이스 스튜디오로 목소리를 복제할 때는 목소리 주인의 허락이 반드시 필요합니다. 허락 없는 복제나 사칭 목적 사용은 금지됩니다.
- 윈도우 엔비디아 포터블 판은 그래픽카드 세대(20 시리즈 이상 여부)에 맞는 파일을 골라야 하므로 내 GPU 모델을 먼저 확인해야 합니다.

## 출처

- [https://dasikyeo.com/guides/free-github-alternatives-6?fbclid=PAVERFWAVj3bhleHRuA2FlbQIxMABwZG9mAmZkaWQWUSLPhUDtO3jVoM9PnEcYseJA-J7-53NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_0HEx_VOCYOQMQR66eTegwH0ocUN_Zy5kXYhxpLZmTbkLJPWqPMyoTtlR-R_aem_e_S8tkFEDBkk4ASiolRScA](https://dasikyeo.com/guides/free-github-alternatives-6?fbclid=PAVERFWAVj3bhleHRuA2FlbQIxMABwZG9mAmZkaWQWUSLPhUDtO3jVoM9PnEcYseJA-J7-53NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_0HEx_VOCYOQMQR66eTegwH0ocUN_Zy5kXYhxpLZmTbkLJPWqPMyoTtlR-R_aem_e_S8tkFEDBkk4ASiolRScA)
