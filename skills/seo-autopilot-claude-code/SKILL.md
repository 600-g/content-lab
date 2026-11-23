---
name: seo-autopilot-claude-code
description: **Claude Code**가 내 웹사이트 코드 폴더 안에서 직접 **SEO 담당자**처럼 일하는 오픈소스 스킬. 매일 깨진 페이지를 고치고, 매주 구글 2페이지 검색어를 1페이지로 끌어올리는 작업을 **PR**로 올려준다.
origin: content-lab
created: 2026-11-17
grade: S
difficulty: 중급
category: 자동화
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://adu-seo-autopilot.vercel.app/?fbclid=PAVERFWAVop-pleHRuA2FlbQIxMABwZG9mAmZkaWQWUSWE_fwEWJN7fsZwdTpVeLiQfkUNTXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1FA6xEG6or_jxmYpaBpfsjIWuaJ1tuJDfEI4t3-ADeuQMMc3BF7KXCa72QX_aem_zPjzdPWQv60R9Ucjhspf2w
---

# 클로드가 내 사이트 SEO 자동 점검

💡 **Claude Code**가 내 웹사이트 코드 폴더 안에서 직접 **SEO 담당자**처럼 일하는 오픈소스 스킬. 매일 깨진 페이지를 고치고, 매주 구글 2페이지 검색어를 1페이지로 끌어올리는 작업을 **PR**로 올려준다.

## 이게 뭔가요?

SEO 오토파일럿은 Ilias Ism이 공개한 SEO 스킬 묶음(Illyism/seo-skills) 안에 들어 있는 스킬 하나다. MIT 라이선스로 깃허브 별 1,200개 이상을 받았고, 만든 사람이 혼자 쓰던 프롬프트를 530명이 달라고 해서 공개한 글이 조회수 200만을 넘겼다.

쉽게 말해 대행사에 맡기던 검색 노출 관리를 **Claude Code**가 내 웹사이트 코드를 직접 고치면서 대신 해주는 구조다. 조언 문서는 쓰지 않는다. 새 페이지·문구 수정·리다이렉트처럼 사이트에 실제로 반영되는 변경만 일로 친다. 그래서 내 웹사이트 코드가 들어 있는 폴더(깃 저장소)에서 돌려야 하고, 아임웹·윅스·노션처럼 화면에서 만드는 사이트는 Claude가 고칠 코드 폴더가 없어서 쓸 수 없다.

💰 유료 필요: 없음 (스킬 자체는 무료, 다만 매일 돌릴 때마다 지금 쓰는 **Claude Code** 요금제 사용량이 들어간다)
✅ 무료 대안: 해당 없음 — Claude Code 전용 스킬

## 따라하기

### 1. 제일 쉬운 방법 — 이것만 붙여넣기

아래 박스를 통째로 복사해서 내 웹사이트 코드 폴더에서 Claude Code를 켜고 붙여넣으면 된다. 설치부터 첫 실행까지 Claude가 한 단계씩 확인하면서 진행한다.

```
Illyism/seo-skills에 있는 seo-autopilot 스킬을 세팅해줘. https://github.com/Illyism/seo-skills README를 먼저 읽고 거기 적힌 설치 방법대로만 해줘. 스킬은 seo-autopilot 하나만 설치해줘. 한 단계씩 하고 다음 단계로 넘어가기 전에 나한테 확인받아줘. 네가 직접 못 하는 슬래시 명령이나 키·비밀번호가 필요하면 멈추고 내가 뭘 입력하면 되는지 정확히 알려줘. 키는 화면에 절대 출력하지 마. 세팅이 끝나면 잘 돌아가는지 보여주고 쓰는 예시 하나만 알려줘. 내가 보고 따라 하는 가이드: https://adu-seo-autopilot.vercel.app
```

다음 날부터는 같은 폴더에서 이 한 줄이면 된다.

```
seo-autopilot 오늘 분 돌려줘. 끝나면 고친 것과 내가 확인할 것만 짧게 알려줘.
```

PR이 올라오면 내용을 보고 괜찮은 것만 반영한다. Claude가 고친 걸 내가 결재하는 구조다. 주간·월간 작업은 때가 되면 같은 한 줄로 같이 돌아간다.

### 2. 직접 설치하기 (1번 프롬프트를 썼다면 생략 가능)

준비물은 로그인된 **Claude Code**와 내 웹사이트 코드가 들어 있는 폴더(깃 저장소). 설치 명령에 Node.js의 `npx`가 필요하다.

웹사이트 코드 폴더로 이동한다.

```
cd 내-웹사이트-폴더
```

스킬 하나만 설치한다.

```
npx skills add Illyism/seo-skills --skill seo-autopilot -a claude-code
```

제목 다듬기·블로그 글 손보기·카피라이팅까지 묶음 전체를 원하면 이걸 쓴다.

```
npx skills add Illyism/seo-skills -a claude-code
```

Claude Code를 다시 켠다. 스킬은 켤 때 목록에 올라온다.

```
claude
```

### 3. 다섯 줄 채우기

스킬이 받는 설정은 다섯 줄이 전부다. 영어 항목 이름은 그대로 두고 값만 한국어로 써도 된다.

| 항목 | 쓰는 법 |
|---|---|
| Site | 내 웹사이트 주소. 예) https://내사이트.com |
| Product | 뭘 하고 누가 사는지 한 문장. 예) 동네 필라테스 강사가 쓰는 회원 예약 앱 |
| Conversion | 성과로 칠 행동 하나. 예) 회원가입·상담 예약 |
| Competitors | 경쟁사 3~8곳 이름. 모르면 find them |
| Ship mode | PR for review(내가 보고 반영 · 처음엔 이쪽이 안전) 또는 merge when the build passes(빌드 통과 시 자동 반영) |

### 4. 첫 실행과 매일 돌리기

아래 프롬프트에서 다섯 줄을 내 값으로 바꿔 Claude Code에 붙여넣는다. 첫 실행은 셋업이다. `seo/` 폴더에 상품 정보·검색어 지도·할 일 목록·작업 기록을 만들고 가장 효과 큰 수정 세 건을 끝낸다.

```
seo-autopilot 스킬을 실행해줘.
Site: https://내사이트.com
Product: (뭘 하고 누가 사는지 한 문장)
Conversion: (회원가입 / 상담 예약)
Competitors: find them
Ship mode: PR for review
```

만들어진 `seo/context.md`를 열어 상품 설명과 가격이 맞는지 확인한다. 여기가 틀리면 이후 모든 글이 틀린다.

매일 한 번 다시 돌린다. 손으로 돌려도 되고 예약을 걸어도 된다. 지난 리포트가 7일 넘었으면 주간 작업을, 검색어 지도가 30일 넘었으면 월간 작업을 알아서 같이 한다.

구글 Search Console을 연결한다(있으면 Ahrefs나 분석 도구도). 실제 순위 숫자가 있어야 2페이지 검색어 작업을 한다. 연결이 없으면 지어내지 않고 뭐가 빠졌는지 리포트에 적는다.

## 활용 예시

- 매일: 사이트맵의 주소를 전부 열어본다. 열리지 않는 페이지·여러 번 돌아가는 리다이렉트·잘못 걸린 대표 주소(canonical)·실수로 붙은 noindex·끊긴 내부 링크·빠진 제목과 설명을 찾아서 고친다. 최근 커밋에서 가격이나 기능이 바뀌었으면 옛 내용이 남은 페이지를 바로잡고 할 일 목록 맨 위 한 건을 끝낸다.
- 매주: 구글에서 8~20위에 걸린 검색어를 고른다. 1~3위 페이지를 열어 왜 이기는지 보고 내 페이지 첫 문단·빠진 내용·제목·내부 링크를 고친다. 작은 수정 12건 이상·색인 확인·경쟁사 사이트맵 비교도 하고, 챗GPT·퍼플렉시티·구글 AI 답변에 구매자 질문 25개를 물어서 내 회사가 언급되는지 기록한다. 끝나면 짧은 주간 리포트를 쓴다.
- 매달: 검색어 지도를 새로 짠다. 글은 쓸 가치가 있을 때만 최대 12편·공정한 경쟁사 비교 페이지·가입 없이 쓰는 무료 도구 하나·링크 제안 초안을 만든다.

## 주의사항

- **웹사이트 코드가 있어야 고친다.** 아임웹·윅스·노션처럼 화면에서 만드는 사이트는 Claude가 고칠 코드 폴더가 없어서 쓸 수 없다.
- **순위가 오르는 데는 몇 주 걸린다.** 스킬은 변경을 반영할 뿐이고 그게 언제 순위에 잡힐지는 구글이 정한다.
- **구글과 AI 답변 기준이다.** 네이버 검색 순위는 다루지 않는다.
- **밖으로 나가는 일은 초안까지만 한다.** 메일 발송·디렉터리 등록·SNS 게시는 하지 않고 내가 보낼 수 있게 초안으로 남긴다.
- **무료라는 건 스킬이 무료라는 뜻이다.** 매일 돌릴 때마다 지금 쓰는 Claude 요금제 사용량이 들어간다. 사이트가 크면 사용량도 커진다.
- **트래픽이 있는 페이지는 함부로 지우지 않는다.** 삭제나 리다이렉트 전에 리포트로 먼저 알려주게 되어 있다. 같은 수정이 두 번 실패하면 멈추고 보고한다.
- **스킬이 권하는 링크·AI 추적 서비스는 유료이고 선택이다.** 없어도 스킬은 그대로 돌아간다.
- **원본 지침**은 깃허브 Illyism/seo-skills 저장소의 `seo/seo-autopilot` 폴더에 있다.

## 출처

- [https://adu-seo-autopilot.vercel.app/?fbclid=PAVERFWAVop-pleHRuA2FlbQIxMABwZG9mAmZkaWQWUSWE_fwEWJN7fsZwdTpVeLiQfkUNTXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1FA6xEG6or_jxmYpaBpfsjIWuaJ1tuJDfEI4t3-ADeuQMMc3BF7KXCa72QX_aem_zPjzdPWQv60R9Ucjhspf2w](https://adu-seo-autopilot.vercel.app/?fbclid=PAVERFWAVop-pleHRuA2FlbQIxMABwZG9mAmZkaWQWUSWE_fwEWJN7fsZwdTpVeLiQfkUNTXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1FA6xEG6or_jxmYpaBpfsjIWuaJ1tuJDfEI4t3-ADeuQMMc3BF7KXCa72QX_aem_zPjzdPWQv60R9Ucjhspf2w)
