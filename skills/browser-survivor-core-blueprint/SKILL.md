---
name: browser-survivor-core-blueprint
description: 브라우저 서바이버(뱀서라이크) 웹게임을 만들 때 쓰는 설계도 — PokéBonk(Three.js+Vite, 3D 포켓몬 서바이버) 역분석에서 뽑은 SoA 적 풀, 종족값 정규화 공식, 스탯 수정자 레지스트리, 데이터 JSON 스키마, 런 체크포인트 API, 프로시저럴 SFX. 주제(크리처·축구 선수·직장인 등)를 바꿔 "이동+자동공격+XP+레벨업 3택+진화+보스" 루프를 새로 만들 때 참고
origin: content-lab
created: 2026-10-25
grade: A
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://github.com/enoq001/browser-survivor-kit (코드·데이터·문서 킷)
  - https://pokebonk.com (v0.8.47, 2026-10-25 번들·/data/*.json 실측)
---

# 브라우저 서바이버 코어 설계도 (PokéBonk 역분석)

## 이게 뭔가요
PokéBonk는 Three.js로 만든 브라우저 3D 뱀서라이크(151마리 중 하나로 시작 → 야생 무리 생존 → 진화 → 얼티밋 → 보스 → 리그/클랜/시즌 메타). 통째로 베낄 대상은 아니고(IP·규모), **"서바이버 장르 코어 6부품"**을 꺼내 쓰는 공급원이다. 원본 코드·에셋·이름은 쓰지 않고 구조·공식·스키마만 가져온다.
**코드는 깃헙 킷에 있다 → `git clone https://github.com/enoq001/browser-survivor-kit`** (MIT, 테스트·헤드리스 시뮬 포함). 아래 부품 설명의 코드는 킷의 해당 파일 요약이며, 새 프로젝트에서는 킷을 복사해 쓰고 여기서 다시 타이핑하지 않는다.

| 부품 | 킷 파일 |
|---|---|
| 1 SoA 적 풀·플래그 | `src/core/soa-pool.ts`, `src/core/flags.ts` |
| 2 종족값 정규화·상성·XP·피해 | `src/core/stats.ts` |
| 3 수정자 레지스트리·3택 | `src/core/stats.ts`(MODS), `src/core/levelup.ts` |
| 4 데이터 스키마·예시 | `src/data/schema.ts`, `data/*.json` |
| 5 런 API·오프라인 폴백·롱폴링 | `src/net/run-client.ts` |
| 6 프로시저럴 SFX | `src/audio/sfx.ts` |
| + 스폰 디렉터 / 시드 RNG / 8방향 스프라이트 / i18n·조사 | `src/core/spawn.ts`, `src/core/rng.ts`, `src/render/spritesheet.ts`, `src/i18n/i18n.ts` |
| + 밸런스 시뮬 | `test/headless-sim.ts` (`npm run sim`) |
| + 스택·도구·IP 체크리스트 | `docs/TECH_STACK_AND_TOOLS.md` |

상세 분석은 킷의 `docs/레퍼런스_3D서바이버_PokeBonk분석.md` 참고.

## 게임 구조 (복제할 루프)
```
스타터 선택 → 런 시작(맵·난이도·모드) → [이동 + 자동공격 + 적 무리 스폰]
  → XP 구슬 줍기 → 레벨업 → 3택(스탯 수정자 / 새 기술 / 기술 강화)
  → 진화(수직 성장 유일 축) → 얼티밋 게이지 → 엘리트/알파/보스 플래그 적
  → 사망 또는 시간 종료 → 결과(기록·연구 포인트·해금) → 허브
```
모드 변형은 같은 런 엔진 위에 플래그만: 서바이벌 / 타임어택 / 무한(XP 배율↑) / 협동(롱폴링) / 리그(시즌 랭킹).

## 부품 1 — SoA 적 풀 (의존성 0)
객체 배열 금지. 고정 크기 TypedArray로 적 N마리(원본 2,200)를 관리한다.
```ts
const N = 2000;
const E = {
  alive: new Uint8Array(N), species: new Uint16Array(N), flags: new Int32Array(N),
  x: new Float32Array(N), y: new Float32Array(N), z: new Float32Array(N),
  hp: new Float64Array(N), maxHp: new Float64Array(N), shield: new Float64Array(N),
  speed: new Float32Array(N), dmg: new Float32Array(N), radius: new Float32Array(N),
  t1: new Uint8Array(N), t2: new Uint8Array(N),          // 타입 인덱스 2개
  xp: new Float32Array(N), anim: new Float32Array(N), atk: new Float32Array(N),
  flash: new Float32Array(N), dying: new Float32Array(N), burn: new Float32Array(N),
};
// 적 역할 비트플래그 — 하나의 적이 여러 역할을 겸함
enum F { Elite=1, Alpha=2, Boss=4, Ranged=8, Flying=16, Healer=32, Shielder=64,
  Capture=128, Charger=256, Swarm=512, Stampede=1024, Shiny=2048, Totem=4096,
  Summoner=8192, Treasure=16384, Object=32768, Remote=65536 }
```
- 스폰 = 빈 슬롯 찾아 필드 채우기, 사망 = `alive[i]=0` (splice 없음)
- 연구/도감 포인트: `Boss 10 / Alpha·Totem 5 / Summoner 4 / Elite 2 / 일반 1` × 배율
- 렌더는 빌보드 스프라이트(InstancedMesh 또는 Canvas2D 배치)로 분리

## 부품 2 — 종족값 → 런 스탯 정규화 (밸런스 한 방)
BST 절대값이 아니라 **비율**만 쓴다. 어떤 종을 골라도 플레이 가능하고, 진화 단계만 수직 성장.
```ts
function runStats(base: {hp,atk,def,spa,spd,spe}, evoStage: number, bonus: Record<string,number>) {
  const total = base.hp+base.atk+base.def+base.spa+base.spd+base.spe;
  const a = (v:number) => v/total*6;          // 평균이면 1.0
  const o = 1 + evoStage*0.12;                 // 진화당 +12%
  const s: Record<string,number> = {
    maxHp: Math.round((70 + 45*a(base.hp))*o), regen: .25+.25*a(base.hp),
    armor: 6*a(base.def)+3*a(base.spd), evasion: .02+.02*a(base.spe),
    moveSpeed: .92+.12*a(base.spe), damage: o,
    physical: .82+.2*a(base.atk), special: .82+.2*a(base.spa),
    attackSpeed:1, projectiles:0, area:1, duration:1, projSpeed:1,
    critChance:.05, critDamage:1.75, lifesteal:0, thorns:0, knockback:1, pickupRange:6,
    xpGain:1, gold:1, luck:0, difficulty:1, eliteDamage:1, extraJumps:0, jumpHeight:1,
    statusChance:1, statusDamage:1, healing:1, superEffective:1, flinch:0, bounces:0,
    enemyAmount:1, megaCrit:0, overheal:0, powerup:1, eliteSpawn:1, slam:1,
  };
  for (const [k,v] of Object.entries(bonus)) s[k] += v;
  return s;
}
```
주제 치환 예: 축구 선수 `{hp:체력, atk:슈팅, def:수비, spa:패스, spd:멘탈, spe:스피드}` 를 그대로 넣으면 끝.

## 부품 3 — 스탯 수정자 레지스트리
레벨업 3택·아이템·비타민·업적 보너스가 **전부 같은 테이블**을 거친다.
```ts
type Kind = 'flat' | 'mult' | 'pctpts';
const MODS: Record<string,[label:string, kind:Kind]> = {
  maxHp:['최대 체력','flat'], regen:['초당 회복','flat'], armor:['방어력','flat'],
  evasion:['회피','pctpts'], moveSpeed:['이동속도','mult'], damage:['피해','mult'],
  attackSpeed:['공격속도','mult'], projectiles:['투사체 수','flat'], area:['범위','mult'],
  critChance:['치명타 확률','pctpts'], critDamage:['치명타 피해','mult'],
  lifesteal:['흡혈','pctpts'], pickupRange:['획득 범위','flat'], xpGain:['경험치','mult'],
  luck:['행운','flat'], eliteDamage:['엘리트 피해','mult'], enemyAmount:['적 수','mult'], /* … */
};
// 표시: flat → "+5", mult → "+15%", pctpts → "+3%p"
```
타입 상성은 뱀서라이크용으로 눌러서 쓴다: `2배→×1.35, 0배→×0.5, 0.5배→×0.8`, 최종 `[0.4, 1.8]` 클램프.
XP 곡선: `xpNext(L) = round(8 + 5.5L + L^1.8)` (L1=15, L10=126, L30=632).

## 부품 4 — 데이터 JSON 스키마 (코드와 분리, `?v=해시`)
```jsonc
// data/species.json[ ]
{"id":1,"key":"slug","name":"표시명","types":["grass","poison"],
 "stats":{"hp":45,"atk":49,"def":49,"spa":65,"spd":65,"spe":45},
 "evoFrom":null,"evoLevel":16,"evoTrigger":"level-up","evoStage":0,"family":1,
 "rarity":"common","abilities":[1]}
// data/moves.json[ ]
{"id":1,"key":"slug","type":"normal","power":40,"cooldown":1.2,"cls":"physical",
 "target":"nearest","ailment":null,"ailmentChance":0,"drain":0,"minHits":null,"maxHits":null}
// data/learnsets.json  { "1": [[moveId, level], ...] }
// data/types.json      { "types":[...], "chart":[[0|.5|1|2]...] }
// data/sprites.json    { "1": {"w":704,"h":2176,"anims":{"walk":{"y":0,"fw":40,"fh":40,"n":6,"rows":8,"d":[4,4,4,4,4,4]},"idle":{},"attack":{},"hurt":{},"faint":{},"charge":{}}} }
```
`sprites.json`의 `rows:8` = 8방향, `d[]` = 프레임별 지속 틱. 8방향 시트는 `sprite-gen-2d-sprite-atlas` 스킬로 생성.

## 부품 5 — 런 기록 API (최소 3엔드포인트 + 오프라인 폴백)
```
POST /auth/guest            {deviceId} → {token}          // 가입 없이 시작, 나중에 /auth/upgrade
POST /runs                  {species, biome, mode, key:멱등키} → {id, seed, ranked}
POST /runs/{id}/checkpoint  {cps:[{t, level, kills, xp, …}]} // 큐에 모아 묶음 전송
```
- `/runs` 실패 시 지수 백오프 3회 → 그래도 안 되면 `{id:'', seed:로컬, ranked:false, offline:true}` 로 **그냥 플레이** 시작
- 체크포인트는 큐 → 전송 중 플래그 → 성공분만 splice. 서버 다운이 게임을 멈추지 않는다
- 협동은 WebSocket 없이 `GET /rooms/{id}?after={seq}&chat={seq}` 롱폴링 → Cloudflare Workers + D1 / 맥미니 단일 프로세스로 충분
- 봇 방지는 Turnstile, 기기 식별은 localStorage `device` UUID

## 부품 6 — 프로시저럴 SFX (효과음 파일 0개)
Web Audio로 `tone(freq, dur, wave, gain, _, delay)` / `noise(dur, gain, cutoff, filterType)` 두 프리미티브만 만들고, 기술별 레시피를 `{cast, impact, charge}` 객체로 등록.
```ts
const SFX = {
  levelUp: a => [523,659,784,1047,1319].forEach((f,i)=>a.tone(f,.3,'square',.08,1,i*.07)),
  deny:    a => { a.tone(200,.15,'square',.1); a.tone(150,.2,'square',.1,1,.12); },
  evolve:  a => { /* 펜타토닉 상승 아르페지오 3.5초 + 밴드패스 노이즈 */ },
  'thunder-wave': { cast: a => { a.pulse(.12,.05,0,120); a.click(.04); } },
};
```
장점: 번들에 오디오 없음, 변주(피치 랜덤)가 공짜. BGM만 ogg.

## 디자인 토큰 (아케이드 톤 참고)
강조색 6종 + 어두운 변형(`red #ff5a5f / orange #ff9a3a / yellow #fc3 / blue #3a8cff / green #36c96a / purple #8a5cff`), 희귀도 5단계(`#9aa4b8 → #36c96a → #3a8cff → #a35cff → #ffb21a`), `radius 22px`, 둥근 제목체 + Nunito, 배경 `#1a1630`. 수치는 참고만 하고 우리 팔레트로 교체.

## 따라하기 (Phase)
킷을 클론한 뒤 `npm i && npm test && npm run sim` 으로 돌아가는지 먼저 확인.
0. **주제 치환 먼저**: 종족 20종 + 기술 20종을 JSON으로 작성(실제 IP 금지, AI 생성 이름·스프라이트)
1. **코어 루프**: Vite+TS, Canvas2D 또는 PixiJS. 이동·자동공격·SoA 적·XP 구슬·레벨업 3택 — 1맵 1종으로 끝까지
2. **데이터 드리븐**: 부품 2·3·4 연결, 종족 바꿔도 코드 수정 0
3. **플래그 적 + 진화 + 타입상성**: Elite/Boss부터, 나머지 플래그는 필요할 때
4. **서버**: 부품 5 (게스트·런·체크포인트) + 리더보드 1개
5. **모바일·PWA**: 세로 캔버스, 터치 조이스틱, `?lang=` i18n 청크, 체인지로그 모듈(`seenVersion` 배지)
완료 조건은 각 Phase를 `/goal`로: "다른 사람 폰에서 3분 런 완주" 식으로 쓴다.

## 주의사항
- 포켓몬 이름·스프라이트·기술명은 설계에도 쓰지 않는다 (PMD 스프라이트는 CC BY-NC → 상업 불가)
- 메타 레이어(클랜·시즌·친구·드레스룸)는 1인 운영 범위 밖 → 리더보드 1개까지만
- 원본의 적 HP 성장 곡선·스폰 간격·3택 희귀도 확률은 **미확인** → 직접 튜닝, `mobile-career-sim-builder`의 헤드리스 밸런스 테스트 방식 재사용
- Three.js 3D는 선택. 루프는 2D에서 동일하게 성립한다

## 출처
- https://pokebonk.com — 번들·`/data/*.json`·CSS 실측 (2026-10-25, v0.8.47)
- 관련 스킬: `replica-benchmark`(분석 방법), `sprite-gen-2d-sprite-atlas`(8방향 시트), `mobile-career-sim-builder`(세로 한 화면·밸런스 검증), `text-sim-viral-kit`(한국어 i18n·시드 RNG·공유 카드)
