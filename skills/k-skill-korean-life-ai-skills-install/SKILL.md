---
name: k-skill-korean-life-ai-skills-install
description: NomaDamas 팀이 개발한 k-skill은 교통, 부동산, 법률, 쇼핑 등 21개 분야의 한국 생활 정보 131개 AI 스킬을 Claude Code의 플러그인 마켓플레이스를 통해 간편하게 설치하고, 자연어 대화로 바로 조회할 수 있게 합니다. MIT 라이선스로 무료이며, 대부분의 공공 데이터는 별도의 API 키 없이 사용 가능합니다.
origin: content-lab
created: 2026-10-05
grade: S
difficulty: 초급
category: 개발
ai_tools: ["Claude", "GPT"]
sources:
  - https://neat-product-c0f.notion.site/AI-125-3ed19ffaaaf1815797e4e857c3a16b2d?pvs=149
  - https://every-ai-guides.vercel.app/posts/k-skill-131-korea?from=dm&fbclid=PAVERFWAVGrMNleHRuA2FlbQIxMABwZG9mAmZkaWQWUQwcMXsS29TVPKpX-TtKypImH0IiZ3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp6fe_fNl9LoWTBELDMcug2aOoDpxY6ziefhOQFzv5eLamvqyZWwMykKhEgcx_aem_ZmFrZWR1bW15MTZieXRlcw
originals:
  - k-skill-korean-life-ai-skills-install | 한국 생활정보 스킬 묶음 설치하기 | https://neat-product-c0f.notion.site/AI-125-3ed19ffaaaf1815797e4e857c3a16b2d?pvs=149
  - k-skill-131-install-guide | 한국생활 스킬 131개 설치하기 | https://every-ai-guides.vercel.app/posts/k-skill-131-korea?from=dm&fbclid=PAVERFWAVGrMNleHRuA2FlbQIxMABwZG9mAmZkaWQWUQwcMXsS29TVPKpX-TtKypImH0IiZ3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp6fe_fNl9LoWTBELDMcug2aOoDpxY6ziefhOQFzv5eLamvqyZWwMykKhEgcx_aem_ZmFrZWR1bW15MTZieXRlcw
---

# 한국 생활정보 131개 AI 스킬 설치 및 활용

## 이게 뭔가요?

k-skill은 교통·부동산·법률·쇼핑·택배처럼 한국에서 살면 꼭 찾게 되는 정보를 **클로드 코드**가 직접 조회하게 해 주는 스킬 131개 모음입니다. 21개 분야로 나뉘어 있고 MIT 라이선스라 무료이며, 깃허브 스타는 8천 개를 넘었습니다. 실거래가·법령·지하철·날씨·미세먼지·주유소 스킬은 기본 프록시를 거치므로 따로 키를 발급받지 않아도 됩니다.

**Claude Code**의 플러그인 마켓플레이스 기능으로 설치하며, 코덱스·오픈코드 같은 다른 코딩 에이전트에서도 npx 명령 하나로 전부 또는 일부만 설치할 수 있습니다.

💰 유료 필요: 없음 — 전부 MIT 라이선스 무료
✅ 무료 대안: 해당 없음 — k-skill 자체가 무료 오픈소스 프로젝트

**분야별 스킬 수**

| 분야 | 스킬 수 | 이런 걸 물어봅니다 |
|---|---|---|
| 이동·교통·여행 | 18 | KTX 시간표, 지하철 도착, 따릉이, 고속버스 좌석, 근처 최저가 주유소 |
| 부동산·주택 | 8 | 실거래가·전월세, 공시가격, LH·SH 청약 공고, 법원 경매 |
| 법률·공공 | 9 | 법령·판례, 등기부등본, 지급명령, 국회 표결 |
| 사업·상권·세무 | 10 | 사업자 상태, 국민연금 가입 사업장, 동네 가게 영업 상태 |
| 정부지원·조달 | 7 | K-Startup 공고, 나라장터 발주계획, 전기차 보조금 |
| 채용·일자리 | 4 | 이력서 기반 공고 매칭, 당근알바 |
| 금융·투자·경제통계 | 11 | 주식 시세, DART 공시, 한국은행 기준금리·환율 |
| 건강·의료 | 5 | 근처 응급실 상태, 의약품·식품 안전 |
| 쇼핑·중고거래 | 12 | 쿠팡·네이버쇼핑·다나와 가격 비교, 당근·번개장터 중고, 택배 조회 |
| 먹거리·주류 | 4 | 농수축산물 가격, 근처 술집, 맛집 |
| 스포츠·경기 | 5 | KBO·KBL·K리그 결과, LCK 분석, 마라톤 일정 |
| 문화·역사·여가 | 6 | 영화관·공연 잔여석, 로또 당첨, 조선왕조실록 |
| 종교 | 1 | 근처 교회·성당·사찰 |
| 교육·장학·학술 | 4 | 장학금, 학교 급식, 도서관 소장 도서 |
| 뉴스·정보·리서치 | 4 | 네이버 뉴스, 네이버 블로그, 긱뉴스 |
| 한국어·글쓰기 | 5 | 맞춤법 검사, AI 티 나는 글 윤문, 글자 수 |
| 날씨·환경 | 4 | 동네 날씨, 미세먼지, 한강 수위 |
| 생활·기타 | 6 | 공휴일, 우편번호, 쓰레기 배출 요일 |
| 개발자·문서 도구 | 4 | HWP 문서 읽기·편집 |
| 운세·작명 | 2 | 사주 풀이, 이름 짓기 |
| 공통 설정·관리 | 2 | 공통 설정, 안 쓰는 스킬 정리 |

## 따라하기

Claude에 k-skill 131개 스킬 묶음을 설치하는 방법은 두 가지입니다:

**방법 1: Claude Code 플러그인 마켓플레이스 이용 (권장)**

1.  **마켓플레이스 등록 (1분)** — 클로드 코드를 열고 아래 명령어를 입력합니다. 131개 스킬이 담긴 목록이 마켓플레이스로 등록되며, 이 단계에서는 아직 아무것도 설치되지 않습니다.

    ```
    /plugin marketplace add NomaDamas/k-skill
    ```
    성공하면 `/plugin` 메뉴의 마켓플레이스 목록에 k-skill이 보입니다.

2.  **131개 스킬 한 번에 설치 (2분)** — 플러그인 하나에 131개가 모두 들어 있습니다. 설치하면 스킬을 `/k-skill:스킬이름` 형태로 부를 수 있습니다. 예를 들어 로또 당첨 확인은 `/k-skill:lotto-results` 입니다.

    ```
    /plugin install k-skill@k-skill
    ```
    성공하면 `/plugin` 의 설치됨 목록에 k-skill이 보입니다.

3.  **k-skill-setup으로 공통 설정 (3분)** — 설치가 끝나면 공통 설정 스킬을 한 번 돌립니다. 필요한 프로그램과 환경 변수를 점검하고, 키가 필요한 기능만 골라 알려 줍니다.

    ```
    k-skill-setup 스킬로 공통 설정을 진행해줘. 지금 바로 쓸 수 있는 스킬과 키가 필요한 스킬을 나눠서 표로 정리하고, 키가 필요한 스킬은 어디서 받는지도 적어줘.
    ```
    성공하면 바로 쓸 수 있는 스킬과 키가 필요한 스킬이 나뉜 표가 나옵니다.

4.  **분야별로 말로 물어보기 (5분)** — 스킬 이름을 몰라도 됩니다. 평소 말투로 물으면 클로드가 설명이 맞는 스킬을 골라 조회합니다. STEP 4에서 원하는 결과가 안 나오면 질문 맨 앞에 `/k-skill:스킬이름` 을 붙이면 그 스킬로 바로 시작합니다.

5.  **여러 스킬을 한 질문에 이어 붙이기 (5분)** — 한 스킬의 결과를 다음 스킬에 넘기면 한 번에 끝납니다. 아래 "활용 예시"에 실제 프롬프트가 있습니다.

**방법 2: GitHub 주소 직접 붙여넣기 (기존 방식)**

1.  Claude를 열고 코워크(Cowork)를 실행합니다. ChatGPT를 쓴다면 워크 화면을 엽니다.
2.  아래 GitHub 주소를 붙여넣고, 하고 싶은 일을 평소 말투로 말합니다. 플러그인 설치나 설정 화면은 필요 없습니다.

    ```
    https://github.com/NomaDamas/k-skill 이거 보고 이번 주말 부산 가는 KTX 시간표 알려줘
    ```
3.  AI가 질문에 맞는 스킬을 고른 뒤 데이터를 조회해서 답합니다. 어떤 스킬을 쓸지는 AI가 정합니다.
4.  명령어로 설치했다면 주소 없이 질문만 해도 됩니다.
5.  일부 스킬은 인증 정보가 필요할 수 있습니다. 설치 뒤 클로드에 아래처럼 요청하면 필요한 설정을 확인해 줍니다.

    ```
    k-skill-setup 실행해줘
    ```

6.  답이 마음에 들지 않으면 지역·기간·조건을 바꿔 다시 묻습니다. 질문 예시는 출발점일 뿐이므로, 내 상황에 맞게 계속 고쳐 가는 것이 가장 중요합니다.

**분야별 대표 스킬 (부동산·법률·쇼핑)**

| 분야 | 스킬 이름 | 하는 일 |
|---|---|---|
| 부동산 | real-estate-search | 아파트·오피스텔·빌라 실거래가와 전월세 |
| 부동산 | housing-official-price | 공동주택·개별주택 공시가격 이력 |
| 부동산 | gongsijiga-search | 개별공시지가 추이와 전년 대비 변동률 |
| 부동산 | building-register-search | 건축물대장 표제부(용도·연면적·층수) |
| 부동산 | lh-notice-search | LH 임대·분양 공고와 마감 여부 |
| 부동산 | sh-notice-search | SH 청약·주택 공고 |
| 부동산 | court-auction-notice-search | 법원 경매 매각공고와 사건 정보 |
| 부동산 | daangn-realty-search | 당근부동산 매물 |
| 법률·공공 | korean-law-search | 법령·조문·판례·유권해석 |
| 법률·공공 | korean-patent-search | 특허·실용신안 검색 |
| 법률·공공 | korean-privacy-terms | 개인정보처리방침·이용약관 생성 |
| 법률·공공 | iros-registry-automation | 등기부등본 열람·저장 흐름 보조 |
| 법률·공공 | corporate-registration-consulting | 법인 설립등기 서류 준비 |
| 법률·공공 | court-payment-order-assistant | 지급명령 신청서 초안과 체크리스트 |
| 법률·공공 | assembly-bill-vote-search | 국회 의안과 본회의 표결 |
| 법률·공공 | gov-overseas-trip-report | 공무 국외출장 보고서 |
| 법률·공공 | sharenuri-facility-search | 공공시설 대관(공유누리) |
| 쇼핑 | coupang-product-search | 쿠팡 상품·로켓배송·특가 |
| 쇼핑 | naver-shopping-search | 네이버 쇼핑 가격비교 |
| 쇼핑 | danawa-price-search | 다나와 최저가와 실구매가 |
| 쇼핑 | market-kurly-search | 마켓컬리 가격·품절 여부 |
| 쇼핑 | daiso-product-search | 다이소 매장 픽업 가능 여부 |
| 쇼핑 | olive-young-search | 올리브영 매장·재고 |
| 쇼핑 | ohou-today-deal | 오늘의집 오늘의딜 특가 |
| 쇼핑 | bunjang-search | 번개장터 중고 매물 |
| 쇼핑 | daangn-used-goods-search | 당근 중고거래 매물 |
| 쇼핑 | daangn-cars-search | 당근중고차 |
| 쇼핑 | consumer-price-safety-search | 참가격 가격 정보와 리콜 정보 |
| 쇼핑 | delivery-tracking | CJ대한통운·우체국 택배 배송 조회 |

## 활용 예시

**부동산**

곧 매매할 건데 어딜 사야 투자하기 좋을까?

```
곧 매매할건데 어딜 사야 투자하기 좋을까?
```

클로드가 아파트·빌라 실거래가와 전월세(real-estate-search), LH 분양·임대 공고(lh-notice-search), 법원 경매 매각공고(court-auction-notice-search)를 찾아 지역별로 모아 비교해 줍니다. 관심 지역과 예산을 같이 적으면 비교 범위가 좁혀집니다.

이 스킬은 어느 동네가 오를지 예측하지 않습니다. 실거래가·청약·경매 자료를 모아 보여 줄 뿐이며, 살지 말지는 그 자료를 보고 직접 판단해야 합니다.

```
마포구 공덕동 아파트 최근 실거래가 알려줘
```

```
지금 접수 중인 LH 청약 공고 있어? 마감일도 같이
```

```
이번 달 서울 법원 경매로 나온 아파트 찾아줘
```

**법률**

```
이거 환불 불가라는데 이거 맞는거야?
```

클로드가 korean-law-search로 관련 법령 조문과 판례, 유권해석을 찾아 줍니다. 판매처의 환불 안내 문구나 약관을 같이 붙여 넣으면 관련 조문과 나란히 놓고 볼 수 있습니다.

iros-registry-automation은 인터넷등기소에서 부동산·법인 등기부등본을 장바구니에 담고, 결제 후 열람·저장하는 과정을 도와줍니다. 결제는 직접 하셔야 합니다.

```
전세 보증금을 못 돌려받고 있어. 관련 법 조문이랑 판례 찾아줘
```

```
이 집 등기부등본 떼는 거 도와줘
```

**쇼핑**

```
이 제품 어디가 최저가인지 찾아와
```

"이 제품" 자리에는 제품명이나 모델명을 넣어 주세요. 클로드가 쿠팡(coupang-product-search), 네이버쇼핑(naver-shopping-search), 다나와(danawa-price-search)에서 같은 상품을 찾아 판매처별 가격을 비교합니다. 다나와 쪽은 배송비를 더한 실구매가와 카드 할인가까지 확인합니다.

```
에어팟 프로 쿠팡, 네이버쇼핑, 다나와 가격 비교해줘
```

**그 밖의 분야**

```
교통: 내일 아침 서울에서 부산 가는 KTX 시간표 알려줘
```

```
투자: 삼성전자 최근 시세랑 공시, 배당 내역 정리해줘
```

```
중고거래: 당근이랑 번개장터에 아이패드 미니 중고 매물 찾아줘
```

```
배송: 이 송장번호 배송 어디쯤인지 알려줘
```

```
날씨: 오늘 우리 동네 미세먼지 어때?
```

**예시 1 — 일상 질문 (STEP 4)**: 아래 다섯 줄 중 하나를 그대로 붙여 넣고 `[동네 이름]`, `[물건 이름]`, `[송장 번호]` 칸만 바꾸면 됩니다.

```
[동네 이름] 아파트 최근 실거래가랑 전세가를 비교해서 표로 보여줘.
환불이 안 된다는 가게 말이 법적으로 맞는지, 관련 법 조문과 판례부터 찾아줘.
[물건 이름]을 쿠팡·네이버쇼핑·다나와에서 비교하고, 당근·번개장터
```

**예시 2 — 스킬 이름 직접 지정 (STEP 4)**: 특정 스킬을 쓰고 싶을 때 질문 맨 앞에 `/k-skill:` 을 붙여줍니다.

```
/k-skill:lotto-results 로또 당첨 번호 알려줘
```

**예시 3 — 여러 스킬 연계 (STEP 5)**: 한 스킬의 결과값을 다음 스킬로 넘겨 복합적인 요청을 처리합니다.

```
마포구 공덕동 아파트 매물을 찾아준 뒤, 실거래가 정보를 real-estate-search 스킬로 넘겨서 상세 정보를 요약해줘.
```

## 주의사항

- 조회만 됩니다. KTX는 시간표 조회만 가능하고 예매·대기·결제·취소는 안 됩니다. 항공권도 검색과 가격 비교까지만 됩니다.
- 등기부등본은 떼는 흐름만 도와주며, 결제는 직접 해야 합니다.
- 부동산·법률·투자 답변은 참고용입니다. 매매·소송 판단은 원문 확인과 전문가 상담을 거쳐 직접 하세요.
- 공공데이터 조회는 개인 비영리 용도로만 사용해야 합니다. 대량 수집이나 접근 제한 우회는 금지입니다.
- 토스증권처럼 내 계좌를 보는 스킬은 사용자의 로그인·인증이 따로 필요합니다.
- 쿠팡, 네이버 같은 서비스 이름은 기능 설명용이며 공식 제휴가 아닙니다.
- 공공 API 프록시 개인정보 처리 안내: k-skill-proxy.nomadamas.org/privacy

### 막혔을 때

- "npx를 찾을 수 없다"고 나오는 경우
- KTX 시간표만 안 나오는 경우

원문에는 이 증상별 해결 방법이 따로 적혀 있지 않습니다. 원문 안내대로 막힌 화면을 캡처해 @moodmode.ai 인스타그램 DM으로 보내면 어디서 막혔는지 같이 봐 준다고 합니다.

## 출처

- [https://neat-product-c0f.notion.site/AI-125-3ed19ffaaaf1815797e4e857c3a16b2d?pvs=149](https://neat-product-c0f.notion.site/AI-125-3ed19ffaaaf1815797e4e857c3a16b2d?pvs=149)
- [https://every-ai-guides.vercel.app/posts/k-skill-131-korea?from=dm&fbclid=PAVERFWAVGrMNleHRuA2FlbQIxMABwZG9mAmZkaWQWUQwcMXsS29TVPKpX-TtKypImH0IiZ3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp6fe_fNl9LoWTBELDMcug2aOoDpxY6ziefhOQFzv5eLamvqyZWwMykKhEgcx_aem_ZmFrZWR1bW15MTZieXRlcw](https://every-ai-guides.vercel.app/posts/k-skill-131-korea?from=dm&fbclid=PAVERFWAVGrMNleHRuA2FlbQIxMABwZG9mAmZkaWQWUQwcMXsS29TVPKpX-TtKypImH0IiZ3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp6fe_fNl9LoWTBELDMcug2aOoDpxY6ziefhOQFzv5eLamvqyZWwMykKhEgcx_aem_ZmFrZWR1bW15MTZieXRlcw)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 한국 생활정보 스킬 묶음 설치하기 | `k-skill-korean-life-ai-skills-install` | [neat-product-c0f.notion.site](https://neat-product-c0f.notion.site/AI-125-3ed19ffaaaf1815797e4e857c3a16b2d?pvs=149) |
| 한국생활 스킬 131개 설치하기 | `k-skill-131-install-guide` | [every-ai-guides.vercel.app](https://every-ai-guides.vercel.app/posts/k-skill-131-korea?from=dm&fbclid=PAVERFWAVGrMNleHRuA2FlbQIxMABwZG9mAmZkaWQWUQwcMXsS29TVPKpX-TtKypImH0IiZ3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp6fe_fNl9LoWTBELDMcug2aOoDpxY6ziefhOQFzv5eLamvqyZWwMykKhEgcx_aem_ZmFrZWR1bW15MTZieXRlcw) |
