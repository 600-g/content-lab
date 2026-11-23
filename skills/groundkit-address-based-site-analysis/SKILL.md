---
name: groundkit-address-based-site-analysis
description: 이 스킬은 건축 공모·설계 작업에서 **주소만 입력**하면 공공데이터를 자동으로 끌어모아 **대지분석 다이어그램**과 **라이노(Rhino) 3DM/DXF 파일**을 자동 생성해 주는 GROUNDKIT 서비스 소개입니다.
origin: content-lab
created: 2026-11-17
grade: C
difficulty: 초급
category: 자동화
ai_tools: []
sources:
  - https://groundkit.tail02e4ae.ts.net/home.html?fbclid=PAVERFWAVo75xleHRuA2FlbQIxMABwZG9mAmZkaWQWUSbk37c241O1rX2piwNp_iV1KUTYSXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9LgJb4wcd1A5XIlDYjtG72HlJuTXy0s6nrFYIEHtLsG8Jlh2B-xM0Zf7fgr_aem_H6hXb5-JwlNUMcN5hM54Yw
---

# 주소 입력으로 대지분석 받기

💡 이 스킬은 건축 공모·설계 작업에서 **주소만 입력**하면 공공데이터를 자동으로 끌어모아 **대지분석 다이어그램**과 **라이노(Rhino) 3DM/DXF 파일**을 자동 생성해 주는 GROUNDKIT 서비스 소개입니다.

## 이게 뭔가요?

건축 설계 공모나 대지 분석 작업을 할 때 가장 반복적이고 지루한 과정이 등고선 따기, 건물·도로 위치 확인, 지형 데이터 정리 같은 수작업입니다. 공모 접수 첫날부터 실무 디자인보다 **데이터 준비**에 시간을 더 쓰는 경우가 많습니다.

GROUNDKIT 은 이 과정을 자동화한 웹 서비스입니다. 대지 **주소만 입력**하면 건물, 건축물대장, 지형, 도로, 고가, 가로수 등 여러 공공데이터를 한 번에 불러와서 실좌표 기반 라이노(Rhino) 파일과 대지분석 다이어그램을 자동으로 만들어 줍니다. 별도 설치가 필요 없고 브라우저만 있으면 됩니다.

데이터 출처는 국토교통부와 국토지리정보원이 제공하는 공공데이터이며, 국내에 없는 일부 표고(고도) 값만 해외 공개 표고 자료로 보완합니다. 어떤 값을 어떻게 보강했는지는 분석할 때마다 화면에 표시됩니다. 측량 원본과 건물 위치 차이는 서울 마곡 기준 중앙값 0.2m 수준이고, 지형은 국토지리정보원 1:5,000 수치지형도 등고선 기반입니다. 서울뿐 아니라 부산·대전·제주 등 전국 대지를 지원합니다.

현재는 **전부 무료**입니다. ✅ 이메일 가입만 하면 다이어그램부터 3DM·DXF 파일까지 모두 받을 수 있고, 카드 등록은 필요 없습니다. 다만 공공데이터 호출 한도 때문에 분석은 하루 10번까지로 제한되며, 한 번 분석한 대지는 다시 열어도 횟수가 줄지 않습니다.

## 따라하기

GROUNDKIT 사용 흐름은 Pick → Run → Get, 세 단계로 구성됩니다.

1. **Pick (대지 선택)**
   주소를 검색하거나 지도에서 대지를 직접 고릅니다. 필지가 여러 개로 나뉘어 있어도 합필해서 하나의 대지로 묶을 수 있습니다.
   - 입력 방식: 주소 검색 · 지도 클릭 · 필지 합필

2. **Run (공공데이터 자동 수집)**
   건물, 건축물대장, 지형, 도로, 고가, 가로수 등 여러 공공데이터를 한 번에 불러옵니다. 진행 상황은 화면에서 단계별로 보여 줍니다.
   - 소요 시간: 반경 500m 대지 기준 **보통 30초 안팎**

3. **Get (결과물 다운로드)**
   라이노 3DM, 캐드 DXF, 다이어그램 PNG·SVG, 등고판 CNC 파일, 팀 공유 페이지로 받을 수 있고, 레이어도 정리된 상태로 제공됩니다.
   - 추가로 받을 수 있는 포맷: GLB, 스케치업(DAE), 대지분석 보고서 PPTX·PDF, 법규 볼륨
   - 기본 제공되는 대지분석 다이어그램은 같은 축척·같은 형식으로 **20여 종**

## 활용 예시

- **공모전 준비**: 부산 사하구 감천동 대지(1:5,000 측량 기준)로 설계 공모에 참가한다고 가정하면, 해당 주소를 입력하고 30초 정도 기다린 후 실좌표가 들어간 라이노 파일과 20여 종 대지분석 다이어그램을 바로 받아 설계 작업에 투입할 수 있습니다.
- **스튜디오 수업**: 여러 학생이 각자 다른 대지를 분석할 때, 각자 주소만 넣어 동일한 포맷(3DM·DXF·다이어그램)의 결과물을 받으면 수업 중 데이터 포맷 통일 문제를 줄일 수 있습니다.
- **여러 필지 통합 검토**: 인접한 필지 여러 개를 하나의 대지로 합필해서 분석하면, 필지 경계를 넘는 통합 개발 검토용 대지분석 자료를 한 번에 받을 수 있습니다.

## 주의사항

- 측량이나 인허가용 자료가 아니라 **공모·설계 검토용 참고 자료**입니다. 실제 인허가나 정식 측량이 필요한 단계에서는 별도 측량을 진행해야 합니다.
- 최근 지은 건물은 공공데이터에 늦게 반영될 수 있어 현황과 차이가 날 수 있습니다.
- 공공데이터 호출 한도 때문에 분석은 **하루 10번까지**로 제한됩니다. 다만 이미 분석한 대지를 다시 열어 보는 것은 횟수에서 차감되지 않습니다.

## 출처

- [https://groundkit.tail02e4ae.ts.net/home.html?fbclid=PAVERFWAVo75xleHRuA2FlbQIxMABwZG9mAmZkaWQWUSbk37c241O1rX2piwNp_iV1KUTYSXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9LgJb4wcd1A5XIlDYjtG72HlJuTXy0s6nrFYIEHtLsG8Jlh2B-xM0Zf7fgr_aem_H6hXb5-JwlNUMcN5hM54Yw](https://groundkit.tail02e4ae.ts.net/home.html?fbclid=PAVERFWAVo75xleHRuA2FlbQIxMABwZG9mAmZkaWQWUSbk37c241O1rX2piwNp_iV1KUTYSXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9LgJb4wcd1A5XIlDYjtG72HlJuTXy0s6nrFYIEHtLsG8Jlh2B-xM0Zf7fgr_aem_H6hXb5-JwlNUMcN5hM54Yw)
