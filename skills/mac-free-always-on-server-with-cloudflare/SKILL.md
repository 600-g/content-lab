---
name: mac-free-always-on-server-with-cloudflare
description: 집 맥(또는 개인 PC)이 꺼져도 봇·웹·게임·앱 서버가 계속 돌게 만드는 전체 설계도. **Cloudflare 가 하는 일**(도메인·프록시·정적 호스팅·터널·서버리스)과 **24시간 서버 선택표**(무료 Oracle / 가성비 유료 Hetzner·Vultr / 게임·GPU), 그리고 **VM 세팅 → cloudflared 터널 → systemd 이전 → 백업·감시**까지 복붙 명령으로 정리. 600g.net 실제 구성 분류표 포함.
origin: content-lab
created: 2026-11-05
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude Code", "도구무관"]
sources:
  - https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/
  - https://developers.cloudflare.com/pages/platform/limits/
  - https://developers.cloudflare.com/workers/platform/pricing/
  - https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/
  - https://site2us.com/en/servers/oracle-cloud-free-tier
  - https://www.hetzner.com/cloud/
  - https://www.vultr.com/pricing/
---

# 맥 없이 24시간 도는 서버 구성 — Cloudflare + VM 설계도

💡 **Cloudflare 는 "현관" 이고 서버가 아니다.** 도메인·HTTPS·정적 페이지·터널·서버리스 함수까지는 Cloudflare 무료로 끝나고, **파이썬 봇·게임 서버처럼 계속 떠 있어야 하는 프로세스는 VM 한 대**가 따로 있어야 한다. 이 문서는 (1) 무엇을 어디에 둘지 분류표, (2) VM 을 무료/유료 중 어디서 빌릴지 결정표, (3) 빌린 VM 에 터널·서비스·백업을 붙이는 복붙 절차다. 원할 때 꺼내서 1시간 안에 적용하는 것이 목표.

## 이게 뭔가요?

### 한 장 요약 (바로 적용용)

```
[사용자] ──HTTPS──▶ Cloudflare (DNS·TLS·캐시·방화벽)  ← 무료, 이미 구독 중인 도메인이 여기
                      ├─ Pages      : 정적 HTML/JS 사이트 (맥 없어도 뜸)              무료
                      ├─ Workers+D1 : 요청-응답형 API, 작은 DB (맥 없어도 뜸)          무료 10만 요청/일
                      └─ Tunnel ───▶ 내 서버 (맥미니 또는 VM) 의 localhost:포트        무료
                                      └─ 상주 프로세스: 봇·FastAPI·게임 서버·크론  ← 이게 "맥 없이" 의 핵심
```

- **맥이 꺼지면 죽는 것** = 터널 뒤에 있는 것 전부. 터널은 "맥 안의 포트를 밖으로 내는 통로" 일 뿐 맥을 대신 돌려 주지 않는다.
- **해결** = 터널의 출구를 맥에서 **VM** 으로 옮긴다. cloudflared 는 리눅스 VM 에서도 똑같이 돌고, 도메인 설정은 CNAME 하나만 바꾸면 된다.
- **추가 구독은 필수가 아니다.** Oracle Cloud Always Free(ARM 2코어 / 12GB / 200GB, 무기한)로 봇·웹 수준은 전부 돌아간다. 유료는 "안정·속도·게임" 이 필요할 때 월 5천~1만 원대부터.

### Cloudflare 가 실제로 하는 일 5가지

| 역할 | 뭘 해 주나 | 요금 | 맥 꺼져도? |
|---|---|---|---|
| DNS + 프록시 | 도메인 → 서버 연결, HTTPS 인증서 자동, DDoS 차단, 캐시 | 무료 | ✅ |
| Pages | 정적 사이트 호스팅 (HTML/JS/이미지). 프로젝트당 파일 2만 개·파일당 25MB·빌드 500회/월 | 무료 | ✅ |
| Workers / D1 / KV / R2 | 서버리스 함수(10만 요청/일), SQLite DB 5GB, 키-값 저장소, 객체 저장 10GB | 무료 | ✅ |
| Tunnel (cloudflared) | 공인 IP·포트포워딩 없이 내 컴퓨터의 localhost 를 도메인에 연결 | 무료 | ❌ 출구 컴퓨터가 살아 있어야 |
| Access | 터널 뒤 서비스에 로그인 벽 (이메일 OTP·Google 로그인), 50명까지 | 무료 | — |

**못 하는 것**: 파이썬·Node 상주 프로세스(디스코드 봇, 자동매매, 게임 틱 루프), 큰 메모리(LLM), UDP(대부분의 게임 넷코드 — 프록시·터널 둘 다 TCP/HTTP 만). 이것들은 VM 이 필요하다.

### 어디에 둘지 결정 규칙

1. 파일만 내보내면 되는가(HTML/JS/이미지/JSON)? → **Pages**
2. 요청 받고 몇 초 안에 답하면 끝나는가(API·폼 저장·집계)? → **Workers + D1/KV**
3. 계속 떠 있어야 하는가(봇·웹소켓·스케줄러·게임 루프)? → **VM + Tunnel**
4. 메모리 16GB 이상이나 GPU 가 필요한가(로컬 LLM·이미지 생성)? → **맥에 남기거나 GPU 시간제 대여**
5. UDP 나 고정 포트가 필요한가(마인크래프트류·실시간 게임)? → **VM 공인 IP 직결(DNS only) + 방화벽**, 터널 불가

## 따라하기

### 0단계 — 내 서비스 분류표부터 채운다 (10분)

아래 양식에 현재 돌고 있는 것을 전부 적는다. 메모리는 `ps -A -o rss=,comm= | awk '{s[$2]+=$1} END {for (k in s) printf "%6d MB %s\n", s[k]/1024, k}' | sort -rn | head` 로 실측.

| 서비스 | 종류 | 메모리 | 지금 위치 | 갈 곳 | 이유 |
|---|---|---|---|---|---|
| (예) 디스코드 봇 + 리모콘 웹 | 상주 Python | ~300MB | 맥 launchd | VM | 셀프봇은 TCP 만 쓰므로 터널 OK |
| (예) 공용 도감 사이트 | 정적 + API | — | 맥 터널 | Pages + Workers/D1 | 읽기 위주, 쓰기는 D1 |
| (예) 로컬 LLM (26B) | 메모리 24GB | 20GB | 맥 | 맥 유지 | 무료 VM 메모리 초과 |

### 1단계 — 서버 선택 결정표 (2026-11 기준, 가입 전 가격 재확인)

| 등급 | 후보 | 사양 / 월 요금 | 한국 리전 | 맞는 용도 | 함정 |
|---|---|---|---|---|---|
| 🆓 무료·무기한 | **Oracle Cloud Always Free** | ARM 2코어 / 12GB / 200GB · 0원 | 서울·춘천 | 봇·FastAPI·소규모 웹·디스코드 게임 봇 | 2026-06-15 에 4코어/24GB → 절반으로 축소. 카드 등록(과금 없음). ARM "용량 없음" 은 며칠 재시도. 7일 유휴(CPU 20% 미만 등)면 회수 대상 — 봇이 돌면 해당 없음 |
| 🆓 무료·무기한 | Google Cloud e2-micro | 공유 1코어 / 1GB / 30GB · 0원 | 없음(미국 3곳) | 봇 1개 | 1GB 라 스왑 필수, 한국까지 150ms+ |
| 💳 크레딧 | AWS Free Plan | $100~200 크레딧 · 6개월 뒤 종료 | 서울 | 실험용 | 2025-07 이후 "12개월 무료 EC2" 없음 — 영구 서버 아님 |
| 💰 가성비 유료 | **Hetzner Cloud** CAX11(ARM 2코어/4GB) · CX22(x86 2코어/4GB) | 약 €4~5 (6~8천 원) | 없음(싱가포르 최근접, 약 80~100ms) | 봇·웹·소규모 API. 가격 대비 최강 | 한국 지연 있음. 가입 시 신분증 요구될 수 있음 |
| 💰 가성비 유료 | **Vultr** Seoul | 1코어/1GB $6 · 2코어/2GB $12~18 | 서울 | 한국 사용자용 웹·게임 로비 | 1GB 는 스왑 필수 |
| 💰 가성비 유료 | 국내(iwinv·가비아·카페24) | 1~2코어/2GB 월 5천~1.5만 원 | 서울 | 한국 지연 최소, 원화 결제 | 해외 대비 사양 낮음. 약정 할인 유혹 주의 |
| 💰 유료·확장 | Oracle 유료 ARM(A1 Flex) | 코어 $0.01/h + GB $0.0015/h → 4코어/24GB ≈ $55 | 서울 | 무료에서 그대로 사양만 올릴 때 | PAYG 전환하면 무료 한도가 계정에 같이 남는다는 보고가 있으나 미확인 |
| 🎮 게임 서버 | Hetzner 전용 서버 / Vultr Bare Metal / Oracle 유료 | 월 4~10만 원대 | Vultr·Oracle 서울 | 실시간 멀티(틱 루프·UDP) | Cloudflare 프록시·터널 못 탐 → 공인 IP + 방화벽 + DDoS 는 Cloudflare Spectrum(유료) 또는 호스트 자체 방어 |
| 🖥 GPU | RunPod · Vast.ai (시간제) | A4000급 $0.2~0.4/h | 해외 | 이미지 생성·파인튜닝 **잠깐** | 24시간 켜면 월 20만 원↑ — 상주용 아님 |

**추천 경로**: ① Oracle 무료로 시작 → ② 안정성·지연이 문제면 Vultr 서울 또는 Hetzner 로 월 1만 원 안쪽 → ③ 실시간 게임이 본격화되면 그때 게임 전용 서버. 한 번에 유료로 가지 말 것 — 터널 구조 덕에 나중에 VM 을 갈아타도 도메인·코드는 그대로다.

### 2단계 — VM 초기 세팅 (Ubuntu 24.04 기준, 15분)

```bash
# 로컬에서 접속 (Oracle 은 ubuntu, Hetzner/Vultr 는 root)
ssh -i ~/.ssh/<키> ubuntu@<공인IP>

# 기본 패키지·시간대·스왑(메모리 4GB 이하면 필수)
sudo apt update && sudo apt -y upgrade
sudo apt -y install git curl ufw python3-venv python3-pip build-essential rsync
sudo timedatectl set-timezone Asia/Seoul
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# 방화벽: SSH 만 열고 나머지는 터널로 (게임 UDP 포트는 여기서 명시적으로 연다)
sudo ufw default deny incoming && sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw enable
```

Oracle 은 **대시보드 쪽 보안 목록(Security List)** 과 **VM 안 iptables** 두 겹이라 포트를 직접 열 땐 둘 다 열어야 한다 (터널만 쓰면 둘 다 건드릴 일 없음 — 이게 터널을 쓰는 가장 큰 이유).

### 3단계 — cloudflared 터널을 VM 에 세우고 도메인을 옮긴다 (10분)

맥의 터널을 "복제" 하지 말고 **VM 전용 새 터널**을 만든다. 같은 토큰을 두 곳에서 돌리면 호스트별 분배가 아니라 **무작위 분산**이라 반쪽이 맥으로 간다.

```bash
# VM 에서
curl -L https://pkg.cloudflare.com/cloudflared-stable-linux-arm64.deb -o cf.deb   # x86 은 -amd64
sudo dpkg -i cf.deb
cloudflared tunnel login                     # 브라우저 URL 이 뜸 → 맥에서 열어 도메인 승인 (사람이 하는 단계)
cloudflared tunnel create vps-main           # 터널 ID 와 ~/.cloudflared/<id>.json 생성

cat > ~/.cloudflared/config.yml <<'EOF'
tunnel: vps-main
credentials-file: /home/ubuntu/.cloudflared/<터널ID>.json
ingress:
  - hostname: digicord.example.net
    service: http://localhost:9876        # ★ http 로. https 로 적으면 TLS 핸드셰이크 실패 → 502
  - hostname: api.example.net
    service: http://localhost:8000
  - service: http_status:404
EOF

# DNS 를 이 터널로 (기존 CNAME 이 있으면 --overwrite-dns)
cloudflared tunnel route dns --overwrite-dns vps-main digicord.example.net
cloudflared tunnel route dns --overwrite-dns vps-main api.example.net

sudo cloudflared service install            # systemd 등록, 부팅 시 자동
sudo systemctl status cloudflared --no-pager
curl -s -o /dev/null -w '%{http_code}\n' https://digicord.example.net/     # 200 이면 끝
```

대시보드(Zero Trust → Networks → Tunnels)에서 토큰 방식으로 만들어도 된다. 그 경우 `cloudflared service install <토큰>` 한 줄이고 ingress 는 대시보드 Public Hostname 에서 편집 — **Type 은 HTTP** 로.

### 4단계 — 서비스를 systemd 로 옮긴다 (서비스당 10분)

맥 launchd 의 `KeepAlive` 에 해당하는 것이 `Restart=always`. 코드·데이터는 rsync, 비밀값은 `.env` 로만.

```bash
# 맥에서 → VM 으로 (가상환경·로그·캐시는 제외)
rsync -avz --exclude venv --exclude '__pycache__' --exclude logs/ \
  ~/myapp/ ubuntu@<공인IP>:/home/ubuntu/myapp/

# VM 에서
cd ~/myapp && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
grep -rn "/Users/" --include=*.py . | head        # ★ 맥 절대경로 하드코딩 잡기 (DB_PATH 사고의 원인)

sudo tee /etc/systemd/system/myapp.service >/dev/null <<'EOF'
[Unit]
Description=myapp
After=network-online.target
Wants=network-online.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/myapp
EnvironmentFile=/home/ubuntu/myapp/.env
ExecStart=/home/ubuntu/myapp/venv/bin/python main.py --no-browser
Restart=always
RestartSec=5
# 메모리 폭주 보호 (12GB VM 기준 봇 하나 2GB)
MemoryMax=2G

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable --now myapp
journalctl -u myapp -f            # 로그 확인
```

**이전 순서**: 맥 쪽 서비스는 끄지 말고 VM 에서 먼저 띄운다 → 도메인 CNAME 을 VM 터널로 돌린다 → 하루 지켜본다 → 맥 launchd 를 `.disabled` 로. 되돌리기는 CNAME 만 다시 바꾸면 된다.

### 5단계 — 백업·감시 (한 번에 20분)

```bash
# 매일 03:30 데이터 백업 → Cloudflare R2 (또는 맥으로 rsync). rclone 설치 후 r2 리모트 설정
sudo apt -y install rclone
rclone config     # type s3 / provider Cloudflare / R2 토큰 (사람이 발급)
( crontab -l 2>/dev/null; echo '30 3 * * * tar czf /tmp/data-$(date +\%F).tgz -C /home/ubuntu/myapp data && rclone copy /tmp/data-$(date +\%F).tgz r2:backups/myapp/ && find /tmp -name "data-*.tgz" -mtime +3 -delete' ) | crontab -

# 외부 감시: UptimeRobot(무료 50개, 5분 간격) 에 https://도메인/healthz 등록 → 죽으면 이메일·텔레그램
# 내부 감시: 112 식 자가 복구 (헬스 실패 2회면 재시작)
sudo tee /usr/local/bin/healthguard.sh >/dev/null <<'EOF'
#!/bin/bash
for svc in myapp:9876 api:8000; do
  n=${svc%%:*}; p=${svc##*:}
  curl -sf -m 5 http://127.0.0.1:$p/healthz >/dev/null || { logger "healthguard: $n down → restart"; systemctl restart $n; }
done
EOF
sudo chmod +x /usr/local/bin/healthguard.sh
( crontab -l; echo '*/5 * * * * /usr/local/bin/healthguard.sh' ) | crontab -

# 무인 보안 업데이트
sudo apt -y install unattended-upgrades && sudo dpkg-reconfigure -plow unattended-upgrades
```

### 6단계 — 게임·앱 서버를 올릴 때의 패턴

| 형태 | 구성 | Cloudflare 통과 |
|---|---|---|
| 웹 게임(Phaser·HTML5) + 웹소켓 서버 | Pages(클라이언트) + VM FastAPI/Node ws(터널) | ✅ 프록시·터널 모두 WebSocket 지원 |
| 디스코드 게임 봇 | VM systemd, DB 는 SQLite → 동시 접속 늘면 Postgres | ✅ (봇은 아웃바운드만) |
| 턴제·비실시간 앱 API | Workers + D1 로 서버리스 (VM 불필요) | ✅ |
| 실시간 액션·UDP 넷코드 | VM 공인 IP 에 DNS only(회색 구름) + ufw 로 해당 포트만, 서울 리전 필수 | ❌ 프록시·터널 불가. DDoS 는 Spectrum(유료) 또는 호스트 방어 |
| 앱 배포 파일(exe·apk·zip) | GitHub Releases + Pages 카드 (`self-updating-app-release-pipeline` 스킬) | ✅ |

실시간 게임 서버 하나를 둘 때 기준: 동시 50명 이하 틱 20Hz 면 Vultr 서울 2코어/4GB(월 $18 안팎)로 충분, 그 위부터 전용 서버.

## 활용 예시

**600g.net 실제 분류 (2026-11-05 실측)** — 도메인 하나에 16개 레코드. 이미 Pages 7개 + 터널 8개 + GitHub Pages 2개 + 집 IP 직결 1개.

| 서비스 | 지금 | 갈 곳 | 메모 |
|---|---|---|---|
| 600g.net · aimaker · saju · omnifootball · ai900 | Pages | 그대로 | 맥 무관 ✅ |
| datemap · exam | GitHub Pages | 그대로 | 맥 무관 ✅ |
| digicord-spr (도감 그림 1,300장) | Pages | 그대로 | 집 터널로 내던 때 장당 1.7초·520 에러 → Pages 로 옮겨 실패 0 |
| digimonauto (디지몬 매크로 + 리모콘) | 맥 터널 :9876 | **VM 1순위** | 셀프봇 + FastAPI ≈ 300MB, 데이터 2.5GB. Oracle 무료로 충분 |
| digicord (공용 도감 API) | 맥 터널 :9876 (같은 프로세스) | VM 과 함께 이동, 장기적으로 Workers+D1 | 읽기 API 20여 개 + 쓰기 6개 |
| api (company-hq FastAPI) · dashboard · trading | 맥 터널 | VM 2순위 | 파이썬 합계 2.5GB 실측 — 12GB 안에 들어감 |
| aiskillbox (Flask + `claude -p`) | 맥 터널 :5050 | 조건부 | VM 에서 Claude CLI 로그인은 되지만 ARM 검증 필요. 구독 사용량은 같은 계정으로 합산 |
| Ollama Gemma 26B · ComfyUI | 맥 | **맥 유지** | 메모리 20GB+ — 무료·가성비 VM 밖 |
| terminal · digitalworld(집 IP A 레코드) | 맥 / 집 | 맥 유지 | 맥 자체 접속용 |

결론: **봇·웹 = VM(무료), LLM·이미지 = 맥** 의 2축. 맥이 꺼져도 사용자 쪽에서 보이는 모든 사이트·봇은 살아 있고, 맥은 "LLM 작업용 워크스테이션" 으로 역할이 바뀐다.

## 💡 아이디어

- **Tailscale 로 맥↔VM 사설망**: VM 의 봇이 맥의 Ollama(`http://mac-tailscale-ip:11434`)를 부르게 하면 "봇은 24시간, LLM 은 맥 켜졌을 때만 고급 기능" 하이브리드가 된다. 맥이 꺼지면 봇은 폴백(Gemini Flash 등)으로.
- **Workers + D1 로 읽기 API 분리**: 도감처럼 읽기 95% 인 서비스는 VM 조차 필요 없다. 하루 1회 VM 에서 JSON 스냅샷을 D1 에 밀어 넣고 Workers 가 서빙 — VM 이 죽어도 사이트는 산다.
- **터널 하나에 호스트 여러 개**: VM 한 대에 서비스 5개를 포트만 달리 띄우고 ingress 에 줄만 추가. VM 을 바꿔도 `config.yml` 과 CNAME 만 옮기면 끝.
- **Cloudflare Access 로 관리 화면 잠그기**: 리모콘·관리자 페이지는 비밀번호 대신 Access(이메일 OTP) 를 앞에 세우면 코드 수정 없이 로그인 벽이 생긴다.
- **블루-그린 VM 교체**: 새 VM 에 같은 systemd 세트를 올리고 CNAME 만 바꾸면 무중단. 무료 VM 이 회수돼도 유료 VM 으로 30분 안에 복귀.

## 주의사항

1. **Oracle 무료 한도는 2026-06-15 부터 2코어/12GB** — 옛 글의 4코어/24GB 로 만들면 30일 뒤 전부 삭제된다. 인스턴스 만들 때 합계를 2 OCPU / 12GB 이하로.
2. **터널 서비스 주소는 `http://`** — `https://localhost` 로 적으면 cloudflared 가 TLS 핸드셰이크 실패 → 502. 대시보드에서도 Type 을 HTTP 로.
3. **같은 터널 토큰을 맥과 VM 에서 동시에 돌리지 말 것** — 호스트별 라우팅이 아니라 무작위 분산이라 절반이 꺼진 맥으로 간다. VM 은 새 터널 + CNAME 교체.
4. **맥 절대경로 하드코딩** — `/Users/…` 가 코드에 남으면 try/except 안에서 조용히 실패해 몇 주를 잃는다(실사고: 트레이딩 봇 DB_PATH). 이전 직후 `grep -rn "/Users/"` 필수.
5. **UDP·고정 포트 게임은 터널 불가** — DNS only 로 공인 IP 를 노출하게 되므로 ufw 로 그 포트만 열고, 플레이어에게 IP 가 보인다는 점을 감수. 숨기려면 Spectrum(유료).
6. **무료 VM 의 유휴 회수**: Oracle 은 7일 연속 CPU 20%·네트워크 20%·메모리 20% 모두 미만이면 회수 대상. 봇이 돌면 안전하지만 "테스트용으로 띄워 두기만" 하면 사라진다.
7. **1~2GB VM 은 스왑 없이 pip install 중 죽는다** — 2단계 스왑 생성을 건너뛰지 말 것.
8. **Claude CLI 를 VM 에서 쓰면 같은 구독 한도를 소모**하고, 홈 아래 cwd 로 부르면 설정 파일이 매 호출 실린다 — `--setting-sources ""` 격리 플래그 유지.
9. **디스코드 셀프봇**은 VM 으로 옮겨도 계정 제재 위험은 그대로. 공인 IP 가 데이터센터 대역으로 바뀌면 로그인 확인이 한 번 더 뜰 수 있다 — 첫 기동은 지켜보며.
10. **가격은 전부 2026-11 기준** — 가입 직전 공식 가격 페이지로 재확인. 환율·세금(VAT 10%)은 별도.

## 출처

- Cloudflare 공식 문서: Tunnel · Pages 한도 · Workers 요금 (frontmatter sources)
- Oracle Always Free 축소 보도: InfoQ 2026-07 · Site2US 2026-10
- 600g.net 실측: `npx wrangler pages project list`, Cloudflare DNS API, `ps` 메모리 합계 (2026-11-05)
- 관련 스킬: `oracle-cloud-free-ai-server-setup`(Oracle 가입·네트워크 함정 7가지 상세) · `self-updating-app-release-pipeline`(앱 배포)
