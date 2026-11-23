# 3D 서바이버 레퍼런스 — PokéBonk 역분석

> 목적: 브라우저 3D 서바이버(뱀서라이크) 웹게임의 구조·데이터·수치·스택을 뽑아 600g 버전 설계에 재사용
> 대상: https://pokebonk.com (v0.8.47, build mvnpa0xv, 2026-10-25) · 제작자 Charcher(@ImCharcher) · 비영리 팬게임
> 수집일: 2026-10-25 · 방법: 내장 브라우저로 번들(main 2.1MB / three 685KB / ko 425KB / news 169KB)·`/data/*.json`·CSS·네트워크 요청 실측. 소스맵 없음(404) → 파일 구조는 추정
> 표기: **실측** = 번들/JSON에서 직접 읽음 · **추정** = 패턴으로 유추 · **미확인**

## 한 줄 결론
Three.js + Vite 바닐라 TS로 만든 **3D 뱀서라이크 + 메타 진행(계정·리그·클랜·시즌·협동)** 풀패키지. 클라이언트는 SoA(Struct of Arrays) ECS로 적 2,200마리를 돌리고, 모든 게임 데이터는 JSON 7종으로 분리, 진행 상황은 `api.pokebonk.com`에 런 단위로 체크포인트 저장. **규모가 매우 큼(UI 문자열 6,311개, 73회 릴리스/9일)** → 통째 복제 대상이 아니라 **엔진 부품 공급원**으로 본다.

## 기술 스택 (실측)
| 항목 | 내용 |
|---|---|
| 렌더 | Three.js (`__THREE__` 전역, 별도 청크 685KB), WebGL 필수, WebGPU 토글 키 `pb.swgpu` 존재 |
| 번들 | Vite ESM. `main`(2.1MB) / `three` / `i18n`(2KB 언어 목록) / `ko` 등 언어별 청크(425KB) / `news`(체인지로그 169KB) / 폰트 서브셋 CSS |
| UI | DOM + CSS(lightningcss, 558KB). 프레임워크 흔적 없음(React/Vue/Svelte 미검출) |
| 데이터 | `/data/pokemon.json`(1025) `moves.json`(919) `learnsets.json` `abilities.json`(314) `types.json`(18×18 차트) `items.json`(151) `sprites.json`(1025) `i18n/{lang}.json` — 전부 `?v=해시` 캐시버스팅 |
| 에셋 | `.glb` 소품(탑·호박 등), `/assets/env/{biome}/atlas.json+png`, `/assets/pmd/{id}.png` 스프라이트시트(PMD SpriteCollab CC BY-NC 4.0), `.ogg` BGM, `.basis` 텍스처 |
| 오디오 | **효과음 전부 Web Audio 프로시저럴 합성**(`tone/noise/kn/kt` 함수, 기술별 `{cast, impact, charge}` 레시피). BGM만 ogg |
| 백엔드 | `https://api.pokebonk.com` REST. Cloudflare(Insights·Turnstile 봇방지). 협동은 WebSocket 없이 **롱폴링**(`GET /rooms/{id}?after=seq&chat=seq`) |
| PWA | manifest(fullscreen), 9개 언어 `?lang=` + `<link alternate>` SEO, JSON-LD |
| 글꼴 | M PLUS Rounded 1c(제목) / Nunito(본문), 서브셋 woff2 |

### API 엔드포인트 (실측 경로, 페이로드는 일부)
```
POST /auth/guest · /auth/register · /auth/login · /auth/logout · /auth/upgrade(게스트→계정)  GET /auth/me
GET/PUT /profile · PUT /profile/prefs {settings,lastSpecies,lastBiome,avatar,frame,title,skins,team}
POST /profile/starter · /profile/actions · /lab/buy
POST /runs {…,key:멱등키} → {id,seed,ranked}   (실패 시 3회 재시도 후 offline:true 로컬 진행)
POST /runs/{id}/checkpoint {cps:[…]}  (큐에 쌓아 묶음 전송)
POST /rooms · /rooms/{id}/join · /rooms/{id}/chat · /rooms/{id}/me   GET /rooms/{id}?after=
```
localStorage 키: `pb.device`(기기 ID) `pb.session` `pb.guest` `pb.last` `pb.pending` `pb.live` `pb.news.seen` `pb.seenVersion` `pb.tours` `pokebonk.lang/theme/touch` `pokebonk.buildPlan.*` `pokebonk.archivePresets.*`

## 구조·흐름
### 화면 (실측: 랜딩 + 문자열 기반 추정)
```
랜딩(언어·게스트입장/계정) → 허브(스타터 선택·팀·드레스룸·연구소·클랜·친구·시즌 보드)
 → 런 설정(맵/바이옴 선택, 난이도, 모드: 서바이벌·타임어택·무한·협동·리그)
 → 인게임 런 → [레벨업 선택지] → [진화] → [얼티밋] → [보스/알파/대장] → 결과(기록·메달·연구 포인트)
 → 보라타운 탑(층 돌파), 제단(도전/수호자/저주/안농…), 이정표, 클랜 보상, 시즌 기록
```
### 인게임 루프 (실측)
- **적 엔티티 = SoA ECS**: `Np=2200` 고정 크기 TypedArray(`x,z,y,hp,maxHp,shield,speed,dmg,radius,scale,flags,t1,t2,xp,atk,anim,burn…`). 객체 배열 없음 → GC 0.
- **적 플래그 비트마스크**: `Elite=1 Alpha=2 Boss=4 Ranged=8 Flying=16 Healer=32 Shielder=64 Capture=128 Charger=256 Swarm=512 Stampede=1024 Shiny=2048 Totem=4096 Summoner=8192 Treasure=16384 Object=32768 Remote=65536`
- **연구 포인트**: 처치 시 Boss 10 / Alpha·Totem 5 / Summoner 4 / Elite 2 / 일반 1 (×배율)
- 플레이어: 기술 슬롯 3(최대 4), 비타민 슬롯 3, 아이템·버프 Map, 점프(extraJumps), 무적프레임
- 허브 맵에 NPC 포켓몬이 `wander/swim/fly` 모드로 배회(홈 좌표+반경)

## 데이터 스키마 (실측)
```jsonc
// pokemon.json[ ] (1025)
{"id":1,"key":"bulbasaur","name":"…","types":["grass","poison"],
 "stats":{"hp":45,"atk":49,"def":49,"spa":65,"spd":65,"spe":45},"bst":318,
 "gen":1,"color":"green","legendary":false,"captureRate":45,"abilities":[65],"hidden":34,
 "evoFrom":null,"evoLevel":null,"evoTrigger":null,"evoItem":null,"evoStage":0,"family":1}
// moves.json[ ] (919)
{"id":1,"key":"pound","type":"normal","power":40,"accuracy":100,"pp":35,"priority":0,
 "cls":"physical","target":"selected-pokemon","ailment":null,"ailmentChance":0,"drain":0,
 "healing":0,"crit":0,"flinch":0,"minHits":null,"maxHits":null,"statChance":0}
// learnsets.json {speciesId:[[moveId,level],…]}
// types.json {types:[18], names:{}, chart:[18][18]}   // 0 / .5 / 1 / 2
// sprites.json {id:{w,h,anims:{walk:{y,fw,fh,n,rows:8,d:[프레임지속]},idle,attack,hurt,faint,charge}}}
// items.json {key:{id,name,desc,icon}}  abilities.json {id:{key,name,desc}}
```

## 핵심 공식 (실측)
**종족값 → 런 스탯 정규화** (`_y(species, evoStage, bonus)`):
```
total = hp+atk+def+spa+spd+spe ;  a(x) = x/total*6  (각 스탯이 평균이면 1.0)
o = 1 + evoStage*0.12                      // 진화 단계당 +12%
maxHp   = round((70 + 45*a(hp)) * o)
regen   = 0.25 + 0.25*a(hp)
armor   = 6*a(def) + 3*a(spd)
evasion = 0.02 + 0.02*a(spe)
moveSpeed = 0.92 + 0.12*a(spe)
damage  = o ;  physical = 0.82+0.2*a(atk) ; special = 0.82+0.2*a(spa)
기본: attackSpeed 1, critChance .05, critDamage 1.75, pickupRange 6, 나머지 1 또는 0
```
→ 종족값 합(BST)이 아니라 **비율**만 쓰므로 어떤 종을 골라도 밸런스가 평평하고, 진화가 유일한 수직 성장.

**타입 상성 압축**: 2배→×1.35, 0배→×0.5, 0.5배→×0.8, 최종 [0.4, 1.8] 클램프. (원작 상성표를 뱀서라이크용으로 눌러 놓음)

**레벨 XP 곡선**: `xpNext(L) = round(8 + 5.5L + L^1.8)`, 무한 모드는 추가 배율. XP 획득 = 기본 × `stats.xpGain` × 난이도 `xpMult`.

**스탯 수정자 체계** (43종, 각각 `flat | mult | pctpts` 타입): maxHp regen armor evasion shieldMax moveSpeed damage physical special attackSpeed projectiles area duration projSpeed critChance critDamage lifesteal thorns knockback pickupRange xpGain gold luck difficulty eliteDamage extraJumps jumpHeight statusChance statusDamage healing superEffective flinch bounces enemyAmount megaCrit overheal powerup eliteSpawn slam + typeBoost{}

## 디자인 토큰 (실측 CSS :root)
`--red #ff5a5f --orange #ff9a3a --yellow #fc3 --blue #3a8cff --green #36c96a --purple #8a5cff` (각 -d 어두운 변형) · 희귀도 `--r0 #9aa4b8 --r1 #36c96a --r2 #3a8cff --r3 #a35cff --r4 #ffb21a` · `--radius 22px` · 테마색 `#1a1630` · 줄무늬 `repeating-linear-gradient(-45deg,…)` · 둥근 제목체+Nunito = "귀여운 아케이드" 톤

## 그대로 가져갈 시스템
**A. 코드째(의존성 0, 내 구현으로 재작성)**
1. SoA ECS 적 풀 + 비트플래그 (TypedArray 고정 크기) — 모바일에서도 수천 마리
2. 종족값 비율 정규화 공식 + 진화 배율 — "어떤 캐릭이든 쓸 만함" 밸런스 한 방
3. 43종 스탯 수정자 레지스트리(`{label, kind}`) + 합산 함수 — 레벨업 선택지·아이템·비타민이 전부 이 하나로 통일
4. Web Audio 프로시저럴 SFX 레시피(`cast/impact/charge`) — 효과음 파일 0개
5. 런 시작 멱등키 + 체크포인트 큐 + 오프라인 폴백 — 서버 끊겨도 플레이 계속
6. 스프라이트시트 메타(`anims.{y,fw,fh,n,rows,d[]}`) 포맷 — 8방향 2D 빌보드를 3D에 얹는 구조

**B. 설계 패턴**
- 게임 데이터 전부 `/data/*.json?v=hash` 분리(코드 배포와 데이터 배포 분리)
- 언어별 JS 청크 + `?lang=` + `<link alternate>` (SEO·번들 절감)
- 체인지로그를 코드 모듈(`news.js`)로 넣고 `pb.seenVersion`으로 "새 소식" 배지
- 협동을 WebSocket 없이 롱폴링 `?after=seq` — Cloudflare Workers/맥미니 단일 서버로 충분
- 게스트 = 기기 ID 기반 서버 계정, 나중에 `/auth/upgrade`

**C. 안 가져올 것**
- 포켓몬 IP 전체(이름·스프라이트·기술명·세계관) — 법적 리스크, 600g 브랜드와 무관
- 클랜·시즌·친구·드레스룸 등 메타 레이어 — 1인 운영 범위 초과
- Three.js 3D 지형 — 2D/2.5D로 시작해도 루프는 동일

## 약점·주의
- **IP**: 닌텐도 팬게임 → 언제든 테이크다운 가능. 스프라이트 CC BY-NC(상업 불가). 우리 버전은 **가상 크리처 + AI 생성 에셋** 필수
- 9일간 73회 릴리스 = 핫픽스 폭주. 메타 기능이 버그 표면적을 키움
- 초기 로드 3MB+ JS + 데이터 JSON 7종 → 저사양 모바일 진입 느림(실측 캔버스 579×858 세로)
- 소스맵 미배포, 코드 미니파이 → 여기 수치는 번들 실측이지만 **밸런스 테이블(적 HP 성장·스폰 간격·웨이브 타이밍)은 미확인**

## 600g가 만들 때 (CPO 추천안)
- **판정: 부품만 가져온다.** 통째 복제는 IP·규모 둘 다 부적합. 대신 위 A-1~6을 **범용 "브라우저 서바이버 코어" 모듈**로 만들어 두면 주제 치환이 자유로움
- 주제 치환 후보: ① 600g 오리지널 크리처(AI 생성 8방향 스프라이트 → `sprite-gen-2d-sprite-atlas` 스킬) ② 기존 자산 재사용 — `mobile-career-sim-builder`의 축구 선수 "종족값"을 그대로 공식에 태워 "축구 서바이버"
- 스택: Vite + TS + **PixiJS 또는 Canvas2D**(3D 생략) · 데이터 `/data/*.json` · 서버는 Cloudflare Workers+D1(게스트·런·체크포인트 3엔드포인트만) · 호스팅 `xxx.600g.net`
- Phase: 1 코어 루프(이동·자동공격·SoA 적·XP·레벨업 3택) → 2 데이터 드리븐(JSON 종족·기술 20종) → 3 진화·타입상성·보스 플래그 → 4 서버 런 기록·리더보드 → 5 모바일 터치·PWA

## 미확인
- 적 HP/수 시간 성장 곡선, 스폰 간격, 런 제한 시간, 레벨업 선택지 개수·희귀도 확률
- 얼티밋 게이지 충전 규칙, 진화 트리거(레벨? 아이템?)
- 서버 스택(Workers인지 별도 VPS인지), 리더보드 랭킹 산식
- 인게임 화면 실제 UI(게스트 계정 생성이 필요해 진입 안 함)
