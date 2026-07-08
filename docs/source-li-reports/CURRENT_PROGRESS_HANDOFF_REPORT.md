# CURRENT_PROGRESS_HANDOFF_REPORT

## 1. 褰撳墠涓€鍙ヨ瘽缁撹

V2 `glasses_sdk_agentd` 宸插叿澶囩幇鍦烘紨绀哄熀纭€锛氱溂闀滅甯搁┗ Agent + Windows `demo_backend` + WebSocket 鍥剧墖鍥炰紶 + 涓枃 HUD/TTS + 瀹炰綋閿帹杩涘凡鍦ㄦ渶杩戜竴杞?`20260630_135220` 鐣欎笅鍙氦鎺ヨ瘉鎹紱浣嗗綋鍓嶅悗绔繘绋嬫鍒绘湭鍦?`127.0.0.1:8790` 鍝嶅簲锛屼笖鏈€鏂板浘鐗囨病鏈夋竻妤氭媿鍒扮暘鑼勫拰楦¤泲锛屼笅涓€姝ヤ粛闇€鎴寸溂闀滃湪鐪熷疄椋熸潗鍦烘櫙涓嬪畬鎴愪竴娆″畬鏁翠汉宸ラ獙鏀躲€?
绂佹鎶婂綋鍓嶇姸鎬佹弿杩版垚鈥滆嚜鍔ㄨ瘑鍒畬鎴愨€濇垨鈥滃帹鎴垮姪鎵嬪畬鍏ㄥ彲鐢ㄢ€濄€傚綋鍓嶈瘑鍒ā寮忓簲缁х画鏍囪涓?`vision_mode=manual_confirm`銆?
## 2. 褰撳墠宸ョ▼璺緞涓庡叧閿洰褰?
Windows 宸ョ▼鐩綍锛?
```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li
```

涓昏鐩綍鐜扮姸锛?
```text
work/                 瀛樺湪銆傚寘鍚?glasses_sdk_agent銆乬lasses_sdk_agentd銆佹湰鍦版帰閽堝拰 SDK 娴嬭瘯鏉愭枡銆?reports/              瀛樺湪銆傚寘鍚?V1/V2 鎶ュ憡锛屾湰鎶ュ憡涔熸斁鍦ㄨ繖閲屻€?docs/                 瀛樺湪銆傚寘鍚?ADB-free 杩愯璁″垝鍜?SDK 鎺ㄩ€佹祦绋嬫枃妗ｃ€?demo_backend/         瀛樺湪銆傛寮忔渶灏忓帹鎴?Demo 鍚庣锛屽寘鍚?server.py銆乻tatic/銆乨emo_runs/銆?scripts/              涓嶅瓨鍦ㄣ€?demo_runs/            椤跺眰涓嶅瓨鍦紱瀹為檯浣嶇疆鏄?demo_backend/demo_runs/銆?releases/             涓嶅瓨鍦ㄣ€?```

CentOS SDK 宸ョ▼鍙纭锛?
```text
/home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/                         瀛樺湪
/home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples/glasses_sdk_agent/   瀛樺湪
/home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples/glasses_sdk_agentd/  瀛樺湪
```

CentOS `examples/glasses_sdk_agentd/` 褰撳墠鍖呭惈锛?
```text
glasses_sdk_agentd.c
Makefile
README.md
zh_font.h
```

Git 鐘舵€侊細

```text
褰撳墠鐩綍瀛樺湪 .git 鐩綍锛屼絾 git 鍛戒护杩斿洖 fatal: not a git repository銆?褰撳墠鐩綍涓嶆槸鍙敤 git 浠撳簱锛屾棤娉曠敤 git status 鍒ゆ柇鍙樻洿銆?```

## 3. 鏈€鏂版湁鏁堟枃浠舵竻鍗?
| 鏂囦欢 | 鐘舵€?| 澶囨敞 |
| --- | --- | --- |
| `work/glasses_sdk_agentd/glasses_sdk_agentd.c` | 瀛樺湪 | 褰撳墠鏈€鏂版湁鏁?V2 agentd 婧愮爜锛屾湰鍦版椂闂?2026-06-30 13:50:55銆?|
| `work/glasses_sdk_agentd/Makefile` | 瀛樺湪 | V2 agentd 浜ゅ弶缂栬瘧 Makefile銆?|
| `work/glasses_sdk_agentd/README.md` | 瀛樺湪 | README 涓鍙ｇず渚嬩粛鏈夋棫绔彛 `8787`锛岄渶瑕佷汉宸ユ敞鎰忋€?|
| `reports/GLASSES_SDK_AGENTD_V2_REPORT.md` | 瀛樺湪 | V2 鍒濈増鎶ュ憡锛岄儴鍒嗗唴瀹逛粛鏄棫 `8788` 涓存椂 WebSocket 楠屾敹鑴氭湰銆?|
| `docs/ADB_FREE_DEMO_RUNTIME_PLAN.md` | 瀛樺湪 | ADB-free 杩愯璁″垝锛岄儴鍒嗗唴瀹逛粛鏄棫 `8788` 涓存椂楠屾敹璺緞銆?|
| `reports/V2_FIELD_DEMO_FREEZE_REPORT.md` | 涓嶅瓨鍦?| 闇€瑕佸悗缁ˉ鍏咃紝涓嶈璇涓哄凡鏈夊喕缁撴姤鍛娿€?|
| `docs/INPUT_EVENT1_BUTTON_NOTE.md` | 涓嶅瓨鍦?| 鎸夐敭鎶€鏈娉ㄥ皻鏈嫭绔嬫垚鏂囨。銆?|
| `docs/FIELD_DEMO_RUNBOOK.md` | 涓嶅瓨鍦?| 鐜板満婕旂ず Runbook 灏氭湭鐢熸垚銆?|
| `demo_backend/server.py` | 瀛樺湪 | 褰撳墠姝ｅ紡鏈€灏忓帹鎴?Demo 鍚庣锛岄粯璁?`0.0.0.0:8790`銆?|
| `demo_backend/static/index.html` | 瀛樺湪 | 鍓嶇鎺у埗鍙板瓨鍦紱褰撳墠鏂囦欢鍦?PowerShell 杈撳嚭涓樉绀轰贡鐮侊紝闇€缁熶竴 UTF-8 妫€鏌ャ€?|
| `scripts/start_demo_backend.bat` | 涓嶅瓨鍦?| 鍚姩鑴氭湰缂哄け銆?|
| `scripts/start_demo_backend.ps1` | 涓嶅瓨鍦?| 鍚姩鑴氭湰缂哄け銆?|
| `scripts/print_windows_ip.ps1` | 涓嶅瓨鍦?| IP 鎵撳嵃鑴氭湰缂哄け銆?|
| `scripts/check_demo_ready.ps1` | 涓嶅瓨鍦?| Ready 妫€鏌ヨ剼鏈己澶便€?|
| `reports/REAL_KITCHEN_MIN_LOOP_REPORT.md` | 涓嶅瓨鍦?| 鐪熸満鏈€灏忛棴鐜姤鍛婂皻鏈嫭绔嬬敓鎴愩€?|

## 4. V2 agentd 褰撳墠鐘舵€?
鐪奸暅绔畨瑁呰矾寰勬寜鐜版湁娴佺▼涓猴細

```text
/userdata/glasses_agent/glasses_sdk_agentd
```

缂栬瘧鏋舵瀯宸插湪 CentOS 鏋勫缓浜х墿涓彧璇荤‘璁わ細

```text
/home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples/build/glasses_sdk_agentd:
ELF 32-bit LSB executable, ARM, dynamically linked, not stripped
```

`glasses_sdk_agentd` 鍔熻兘鐘舵€侊細

- 甯搁┗杩涚▼璁捐锛氬惎鍔ㄥ悗杩涘叆 WebSocket client 寰幆锛屼笉鏄瘡鏉″懡浠ゅ惎鍔ㄤ竴娆°€?- 鏀寔鍛戒护锛歚STATUS`銆乣SPEAK`銆乣DISPLAY`銆乣CAPTURE` / `START_KITCHEN_DEMO`銆乣WAIT_BUTTON`銆乣RUN_DEMO`銆乣DEMO_DONE`銆?- 鍥剧墖鍥炰紶锛歛gentd 鍦?`CAPTURE_BEGIN` 鍚庡彂閫?WebSocket binary锛屽啀鍙戦€?`CAPTURE_OK`銆?- 瀹炰綋閿細褰撳墠浠ｇ爜涓?`wait_button` 浼氳繛鎺ュ畼鏂?GPIO Hub 鍋氬熀纭€妫€鏌ワ紝浣嗙湡姝ｇ殑鏈夋晥鎸夐敭纭鏉ヨ嚜 `/dev/input/event1` 鐨?`KEY_POWER`锛岃繖鏄綋鍓嶇溂闀滃瀷鍙?鍥轰欢鐨勫疄娴嬪厹搴曟柟妗堛€?- 涓枃 HUD锛氬凡鍔犲叆 `zh_font.h` 浣嶅浘瀛楀簱鏀寔锛涚敤鎴风幇鍦虹‘璁よ繃鐪奸暅灞忓箷鏄剧ず涓枃锛屼笉鍐嶆槸涓€涓查棶鍙枫€?
宸叉湁鎶ュ憡鍜?demo run 璇佹嵁琛ㄦ槑鏇惧嚭鐜帮細

```text
WS_CONNECTED
DEMO_DONE
```

浣嗘湰杞病鏈夐噸鏂板惎鍔ㄨ澶囨垨 agentd锛屽綋鍓嶇溂闀滅杩涚▼瀹炴椂鐘舵€佹湭閲嶆柊楠岃瘉銆?
## 5. ADB 渚濊禆鐜扮姸鍒ゆ柇

褰撳墠鍒ゆ柇锛?
```text
涓绘祦绋嬪凡鍒濇鎽嗚劚姣忔 adb shell銆?```

渚濇嵁锛?
- `reports/GLASSES_SDK_AGENTD_V2_REPORT.md` 璁板綍锛氬惎鍔?agentd 鍚庢墽琛岃繃 `adb kill-server`锛學ebSocket 娴佷粛鏀跺埌 `DEMO_DONE`銆?- 鏈€鏂?run `demo_backend/demo_runs/20260630_135220/summary.md` 璁板綍锛?
```text
adb_used_to_advance_mainflow: False
demo_done_received: True
final_conclusion: MANUAL_DEMO_OK
```

褰撳墠 ADB 鍏佽鐢ㄩ€旓細

- 瀹夎锛?- 棣栨鍚姩锛?- 璋冭瘯锛?- 宕╂簝鍚庨噸鍚€?
褰撳墠 ADB 涓嶅簲浣滀负锛?
- 姣忎竴姝?`speak`锛?- 姣忎竴姝?`display`锛?- 姣忎竴姝?`capture`锛?- 姣忎竴姝?`wait_button`锛?- demo 涓绘祦绋嬫帹杩涖€?
娉ㄦ剰锛氱幇鍦烘紨绀哄墠浠嶉渶瑕佺‘璁?agentd 宸茬粡鍦ㄧ溂闀滀笂甯搁┗骞惰繛涓?Windows 鍚庣銆傛紨绀洪樁娈靛簲鎷旀帀 USB/Type-C锛岄伩鍏嶈鎶?ADB 褰撴垚涓婚摼璺€?
## 6. Windows demo_backend 褰撳墠鐘舵€?
鍚庣璺緞锛?
```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\server.py
```

榛樿鍚姩鏂瑰紡鏉ヨ嚜 `demo_backend/README.md`锛?
```text
python demo_backend/server.py --host 0.0.0.0 --port 8790
```

鐩戝惉閰嶇疆锛?
- `server.py` 榛樿 `--host 0.0.0.0`銆?- `server.py` 榛樿 `--port 8790`銆?- agentd 杩炴帴鍦板潃鏍煎紡搴斾负锛?
```text
ws://<Windows_IP>:8790/agent
```

鏈疆鍙妫€鏌ョ粨鏋滐細

- 褰撳墠 `http://127.0.0.1:8790/api/state` 鏃犳硶杩炴帴銆?- 杩涚▼鍒楄〃鏈湅鍒?Python 鍚庣杩涚▼銆?- 鍥犳褰撳墠 Windows 鍚庣姝ゅ埢搴旇涓烘湭杩愯鎴栦笉鍙揪銆?
鍚庣鎬ц川锛?
- 宸蹭粠涓存椂 WebSocket server 鍗囩骇涓烘寮?`demo_backend/server.py`銆?- `reports/GLASSES_SDK_AGENTD_V2_REPORT.md` 鍜?`docs/ADB_FREE_DEMO_RUNTIME_PLAN.md` 浠嶄繚鐣欐棫 `8788` 涓存椂 server 璁板綍锛岃繖浜涙槸鍘嗗彶楠屾敹鏉愭枡锛屼笉鏄綋鍓嶄富鍏ュ彛銆?
鍓嶇鎺у埗鍙帮細

- 璺緞锛歚demo_backend/static/index.html`
- 椤甸潰鎸夐挳鍖呮嫭锛?  - `寮€濮嬬湡鏈哄帹鎴?Demo`
  - `浜哄伐纭璇嗗埆锛氱暘鑼?+ 楦¤泲`
  - `鍐欏叆浜哄伐楠屾敹缁撹`
- 浜哄伐楠屾敹鍕鹃€夊尯鍖呮嫭锛?  - 鎴寸溂闀滅湅鍒?HUD锛?  - 鎴寸溂闀滃惉鍒?TTS锛?  - 鎸夊疄浣撻敭涓旀祦绋嬭繘鍏ヤ笅涓€姝ワ紱
  - 鍥剧墖鏉ヨ嚜鐪奸暅鐪熷疄鎷嶆憚锛?  - demo 涓绘祦绋嬫病鏈変娇鐢?adb shell銆?
椋庨櫓锛氬綋鍓?PowerShell 杈撳嚭涓?`server.py` 鍜?`index.html` 鐨勪腑鏂囧憟鐜颁负涔辩爜锛涚敤鎴风幇鍦虹‘璁ょ溂闀?HUD 涓枃鏄剧ず姝ｅ父锛屼絾鏂囦欢缂栫爜鍜屾帶鍒跺彴璇诲彇鏂瑰紡闇€瑕佸悗缁粺涓€澶嶆牳銆?
## 7. 鍥剧墖鍥炰紶涓庤瘑鍒姸鎬?
鍥剧墖鍥炰紶鐘舵€侊細

- 鐪奸暅鐪熷疄鎷嶇収宸叉垚鍔熶骇鐢熸枃浠惰瘉鎹€?- 鍥剧墖閫氳繃 WebSocket binary 鍥炰紶鍒?Windows 鍚庣銆?- 褰撳墠 demo_backend 涓嶅啀鐢?`adb pull` 浣滀负鍥剧墖涓诲洖浼犺矾寰勩€?- 鏈€鏂板浘鐗囪矾寰勶細

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\demo_runs\20260630_135220\capture_step1.jpg
```

鏈€鏂版枃浠讹細

```text
capture_step1.jpg
size: 242520 bytes
time: 2026-06-30 13:52:21
```

鏈疆浜哄伐鏌ョ湅鍥剧墖缁撹锛?
- 鍥剧墖瀛樺湪锛岀敾闈负鐢佃剳銆佹墜鏈恒€佹闈㈢幆澧冦€?- 娌℃湁娓呮鎷嶅埌鐣寗鍜岄浮铔嬨€?- 鍥犳涓嶈兘鍐欌€滄渶鏂板浘鐗囧唴瀹瑰凡纭鍖呭惈鐣寗鍜岄浮铔嬧€濄€?
璇嗗埆鐘舵€侊細

```text
褰撳墠鏈帴鍏ヨ嚜鍔ㄨ瑙夎瘑鍒€?褰撳墠璇嗗埆妯″紡搴旀爣璁颁负 vision_mode=manual_confirm銆?```

`demo_backend/server.py` 涓汉宸ョ‘璁ゆ帴鍙ｄ細鎶婏細

```text
vision_mode=manual_confirm
objects=["鐣寗","楦¤泲"]
```

杩欒〃绀轰汉宸ョ‘璁ゆ祦绋嬶紝涓嶈〃绀鸿嚜鍔ㄨ瑙夋ā鍨嬭瘑鍒垚鍔熴€?
## 8. HUD / TTS / 瀹炰綋閿姸鎬?
### HUD

鐘舵€侊細

- 宸茶兘鍦ㄧ溂闀?HUD 涓婃樉绀轰腑鏂囷紝鐢ㄦ埛鐜板満纭杩団€滄槸涓枃鈥濄€?- 鏈€鏂?demo run 浜嬩欢涓湁澶氭 `DISPLAY_OK`銆?
璇佹嵁锛?
```text
DISPLAY_OK step 1
DISPLAY_OK step 2
DISPLAY_OK step 3
DISPLAY_OK step end
```

闂锛?
- 褰撳墠婧愮爜/鏃ュ織鍦?PowerShell 杈撳嚭涓瓨鍦ㄤ腑鏂囦贡鐮侊紝闇€瑕佸悗缁粺涓€ UTF-8 妫€鏌ャ€?- `zh_font.h` 鐩墠鏄?demo 鎵€闇€涓枃瀛楃鐨勪綅鍥炬柟妗堬紝鏈潵浠绘剰涓枃鏄剧ず搴旀帴鐪熷疄瀛椾綋娓叉煋鎴栧浘鐗囨覆鏌撱€?
### TTS

鐘舵€侊細

- 宸茶兘鎾姤涓枃锛岀敤鎴蜂汉宸ョ‘璁ゅ惉鍒板０闊炽€?- 鏈€鏂?demo run 浜嬩欢涓湁澶氭 `SPEAK_OK`銆?
璇佹嵁锛?
```text
SPEAK_OK step 1
SPEAK_OK step 2
SPEAK_OK step 3
SPEAK_OK step end
```

渚濊禆锛?
- TTS 鍙兘渚濊禆鐪奸暅绔闊虫湇鍔″拰缃戠粶鐘舵€侊紱涔嬪墠鏇惧嚭鐜扳€滆闊虫湇鍔¤繛鎺ュ紓甯糕€濓紝鐜板満婕旂ず鍓嶉渶瑕佺‘璁ょ溂闀滆仈缃戝拰璇煶鏈嶅姟姝ｅ父銆?
### 瀹炰綋閿?
鐘舵€侊細

- 褰撳墠鎸夐敭鏂规涓?`/dev/input/event1`銆?- 浣庡眰鎺㈤拡鏇炬姄鍒?`/dev/input/event1` 鐨?`EV_KEY code=116`锛屽嵆 `KEY_POWER`銆?- 褰撳墠 agentd 鍙鏂扮殑 `KEY_POWER value=1`锛岄伩鍏嶆澗寮€浜嬩欢鎴栭暱鎸夐噸澶嶉€犳垚杩炶烦銆?- 鏈€鏂板共鍑€ run `20260630_135220` 涓紝涓夋鎸夐敭鍒嗗埆鎺ㄨ繘锛?  - Step 1 -> Step 2锛?  - Step 2 -> Step 3锛?  - Step 3 -> DEMO_DONE銆?
闂锛?
- 瀹樻柟 GPIO Hub 鍦ㄨ繖鍙拌澶囦笂鎶ュ憡 `GPIO0(raw=楂?浣庢湁鏁?鎸変笅)`锛屼絾娌℃湁骞挎挱宸︿晶瀹炰綋閿簨浠躲€?- `/dev/input/event1` 鏄綋鍓嶅瀷鍙?鍥轰欢鐨勫疄娴嬪厹搴曟柟妗堬紱濡傛灉鏇存崲鐪奸暅鍨嬪彿鎴栧浐浠讹紝蹇呴』閲嶆柊纭 input 浜嬩欢璺緞銆?- 灏氭湭鐢熸垚鐙珛 `docs/INPUT_EVENT1_BUTTON_NOTE.md` 鎶€鏈娉ㄣ€?
## 9. 鐪熸満鍘ㄦ埧鏈€灏忛棴鐜繘搴﹁〃

| 鐜妭 | 鐘舵€?| 璇佹嵁 | 闂 |
| --- | --- | --- | --- |
| agentd 甯搁┗ | DONE | V2 鎶ュ憡璁板綍甯搁┗ agentd锛涙渶鏂?run 鏇炬敹鍒板畬鏁翠簨浠舵祦銆?| 鏈疆鏈噸鏂板惎鍔ㄦ垨瀹炴椂纭鐪奸暅杩涚▼銆?|
| WebSocket 杩炴帴 | DONE | 鏈€鏂?run 鏈?`CAPTURE_BEGIN`銆乥inary銆乣DISPLAY_OK`銆乣SPEAK_OK`銆乣BUTTON_OK`銆乣DEMO_DONE`銆?| 褰撳墠鍚庣姝ゅ埢涓嶅彲杈撅紝闇€婕旂ず鍓嶉噸鍚€?|
| ADB-free 涓绘祦绋?| DONE | `summary.md`: `adb_used_to_advance_mainflow: False`锛沄2 鎶ュ憡璁板綍 `adb kill-server` 鍚庝粛鍒?`DEMO_DONE`銆?| 鐜板満蹇呴』閬垮厤 USB/ADB 鍙備笌涓绘祦绋嬨€?|
| 鐪奸暅鐪熷疄鎷嶇収 | DONE | `capture_step1.jpg` 瀛樺湪锛?42520 bytes銆?| 鏈€鏂扮敾闈笉鏄鏉愬満鏅€?|
| WebSocket 鍥剧墖鍥炰紶 | DONE | `CAPTURE_BINARY_RECEIVED` 鍜?`CAPTURE_SAVED`銆?| 鍚庣画闇€鍦ㄧ湡瀹為鏉愬満鏅鏍搞€?|
| manual_confirm | DONE | `summary.md`: `vision_mode: manual_confirm`锛涗簨浠舵湁 `RECOGNITION_OK`銆?| 杩欐槸浜哄伐纭锛屼笉鏄嚜鍔ㄨ瘑鍒€?|
| HUD 涓枃鎻愮ず | DONE | 鐢ㄦ埛鐜板満纭涓枃锛涗簨浠舵湁澶氭 `DISPLAY_OK`銆?| 鏂囦欢/鏃ュ織璇诲彇浠嶆湁涔辩爜椋庨櫓銆?|
| TTS 涓枃鎾姤 | DONE | 鐢ㄦ埛浜哄伐纭鍚埌涓枃璇煶锛涗簨浠舵湁澶氭 `SPEAK_OK`銆?| 鐜板満鍓嶇‘璁よ仈缃戝拰璇煶鏈嶅姟銆?|
| 瀹炰綋閿帹杩?Step 1 -> Step 2 | DONE | `BUTTON_OK step 1` at `13:52:35`銆?| 褰撳墠渚濊禆 `/dev/input/event1` 鍏滃簳銆?|
| 瀹炰綋閿帹杩?Step 2 -> Step 3 | DONE | `BUTTON_OK step 2` at `13:52:54`銆?| 鎹㈣澶囬渶澶嶆牳 input 浜嬩欢銆?|
| Step 3 -> DEMO_DONE | DONE | `BUTTON_OK step 3` at `13:53:10`锛岄殢鍚?`DEMO_DONE` at `13:53:11`銆?| 闇€瑕佸綍鍒剁幇鍦烘紨绀鸿棰戜綔涓烘洿鐩磋璇佹嵁銆?|
| 鑷姩淇濆瓨璇佹嵁鍖?| DONE | `demo_backend/demo_runs/20260630_135220/` 鏈?`capture_step1.jpg`銆乣events.jsonl`銆乣run.log`銆乣summary.md`銆?| 椤跺眰 `demo_runs/` 涓嶅瓨鍦紝瀹為檯鍦?`demo_backend/demo_runs/`銆?|
| 浜哄伐楠屾敹 summary | DONE | `summary.md`: `final_conclusion: MANUAL_DEMO_OK`銆?| 鏈€鏂板浘鐗囨湭鎷嶅埌鐣寗楦¤泲锛屼笅涓€杞湡瀹為鏉愬満鏅粛闇€澶嶆牳銆?|

## 10. 褰撳墠闃诲鐐?
褰撳墠闃诲鐐逛笉鏄?SDK 涓婚摼璺紝鑰屾槸鐜板満婕旂ず鍑嗗鍜岃瘉鎹竴鑷存€э細

1. 褰撳墠 Windows 鍚庣杩涚▼姝ゅ埢鏈繍琛屾垨涓嶅彲杈撅紝`127.0.0.1:8790/api/state` 杩炴帴澶辫触銆?2. 鏈€鏂?`capture_step1.jpg` 娌℃湁娓呮鎷嶅埌鐣寗鍜岄浮铔嬶紝涓嶈兘浣滀负椋熸潗璇嗗埆鍦烘櫙璇佹嵁銆?3. 褰撳墠娌℃湁鑷姩瑙嗚璇嗗埆妯″瀷锛屼粛鏄?`manual_confirm`銆?4. 澶氫釜鏂囨。浠嶅惈鏃т复鏃剁鍙?`8788` / `8787`锛屽綋鍓嶆寮忓悗绔簲浣跨敤 `8790`锛岄渶瑕佸悗缁暣鐞嗘枃妗ｄ絾鏈疆涓嶄慨鏀广€?5. `scripts/` 鐩綍涓嶅瓨鍦紝缂哄皯涓€閿惎鍔ㄣ€両P 鎵撳嵃銆乺eady 妫€鏌ヨ剼鏈€?6. 鏂囦欢/鏃ュ織鍦?PowerShell 杈撳嚭涓瓨鍦ㄤ腑鏂囦贡鐮侊紝闇€缁熶竴 UTF-8 璇诲彇鍜屼繚瀛樼瓥鐣ャ€?7. 鎸夐敭鏂规渚濊禆 `/dev/input/event1`锛岃繖鏄綋鍓嶈澶囧疄娴嬫湁鏁堟柟妗堬紝浣嗕笉鏄法鍨嬪彿淇濊瘉銆?
## 11. 涓嬩竴姝ユ渶楂樹紭鍏堢骇浠诲姟

涓嬩竴姝ュ彧寤鸿鍋氫富绾跨幇鍦洪獙鏀讹紝涓嶅缓璁墿灞曟柊鍔熻兘锛?
1. 鍚姩 `demo_backend` 鍒?`0.0.0.0:8790`銆?2. 纭 Windows IP锛屽苟璁╃溂闀滅 agentd 杩炴帴锛?
```text
ws://<Windows_IP>:8790/agent
```

3. 鎴寸溂闀溿€佹嫈鎺?USB/Type-C锛屽湪鍚屼竴 Wi-Fi 涓嬭窇瀹屾暣涓夋銆?4. 鐢ㄧ湡瀹炵暘鑼勫拰楦¤泲閲嶆柊鎷嶆憚锛岀‘璁?`capture_step1.jpg` 鐨勭敾闈㈢‘瀹炲寘鍚鏉愩€?5. 淇濇寔 `vision_mode=manual_confirm`锛岀敱浜虹‘璁も€滅暘鑼?+ 楦¤泲鈥濄€?6. 浜哄伐纭 HUD 涓枃銆乀TS 涓枃銆佸疄浣撻敭涓夋鎺ㄨ繘銆佹渶缁?`DEMO_DONE`銆?7. 鍕鹃€変汉宸ラ獙鏀堕」骞剁敓鎴?`summary.md`銆?8. 褰曠涓€鐗堢湡鏈烘紨绀鸿棰戯紝浣滀负姣旀棩蹇楁洿鐩磋鐨勪氦浠樿瘉鎹€?
## 12. 涓嶅缓璁户缁姇鍏ョ殑鏀嚎

褰撳墠涓嶈缁х画鎶曞叆锛?
- SPP锛?- BLE锛?- record audio锛?- UI 缇庡寲锛?- 澶фā鍨嬪鏉傛帴鍏ワ紱
- 鏂版灦鏋勯噸鏋勶紱
- 鏍戣帗娲炬敮绾匡紱
- 闈炰富绾?SDK 娉涙祴锛?- WebSocket 鍗忚閲嶆瀯锛?- 鎸夐敭閫昏緫閲嶅啓銆?
## 13. 涓嶈兘涔卞姩鐨勬枃浠跺拰閫昏緫

涓嶈闅忔剰鏀瑰姩锛?
```text
work/glasses_sdk_agentd/glasses_sdk_agentd.c
work/glasses_sdk_agentd/zh_font.h
work/glasses_sdk_agentd/Makefile
demo_backend/server.py
demo_backend/static/index.html
demo_backend/demo_runs/
```

灏ゅ叾涓嶈涔卞姩锛?
- `/dev/input/event1` + `KEY_POWER value=1` 鐨勬寜閿厹搴曢€昏緫锛?- WebSocket binary 鍥剧墖鍥炰紶椤哄簭锛歚CAPTURE_BEGIN` -> binary frame -> `CAPTURE_OK`锛?- `manual_confirm` 娴佺▼锛?- ADB-free 涓绘祦绋嬪垽鏂紱
- `demo_backend/demo_runs/<run_id>/` 鑷姩璇佹嵁杈撳嚭銆?
濡傞渶淇敼锛屽厛澶囦唤褰撳墠鍙敤鐗堟湰锛屽啀鍋氬崟鐐瑰彉鏇村拰鐪熸満鍥炲綊銆?
## 14. 缁欐帴鎵嬩汉鐨勬渶鐭惎鍔ㄦ楠?
褰撳墠鏈€鐭惎鍔ㄦ楠わ細

1. 鍦?Windows 宸ョ▼鐩綍鍚姩鍚庣锛?
```powershell
cd C:\Users\Lenovo\Documents\Codex\2026-06-26\li
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

2. 鎵撳紑椤甸潰锛?
```text
http://127.0.0.1:8790/
```

3. 纭 Windows 鍦ㄥ綋鍓?Wi-Fi 涓嬬殑 IP銆?
4. 纭鐪奸暅绔?agentd 杩炴帴锛?
```text
/userdata/glasses_agent/glasses_sdk_agentd --server ws://<Windows_IP>:8790/agent
```

ADB 鍙厑璁哥敤浜庨娆″惎鍔ㄣ€佸畨瑁呮垨璋冭瘯銆傛寮忔紨绀哄紑濮嬪悗搴旀嫈鎺?USB/Type-C銆?
5. 椤甸潰鐐瑰嚮锛?
```text
寮€濮嬬湡鏈哄帹鎴?Demo
```

6. 绛夊緟鐪奸暅鐪熷疄鍥剧墖鍥炰紶鍚庯紝浜哄伐纭锛?
```text
浜哄伐纭璇嗗埆锛氱暘鑼?+ 楦¤泲
```

7. 鎸夌溂闀滃乏渚у疄浣撻敭涓夋锛屾瘡娆＄瓑寰?HUD/TTS 杩涘叆涓嬩竴姝ュ悗鍐嶆寜涓嬩竴娆°€?
8. 鍒?`DEMO_DONE` 鍚庡嬀閫変汉宸ラ獙鏀堕」骞剁偣鍑伙細

```text
鍐欏叆浜哄伐楠屾敹缁撹
```

## 15. 闇€瑕佷汉宸ョ‘璁ょ殑闂鍒楄〃

1. 褰撳墠鐜板満 Wi-Fi 涓?Windows IP 鏄惁绋冲畾銆?2. 鐪奸暅绔?agentd 鏄惁宸插紑鏈鸿嚜鍚姩鎴栦粛闇€棣栨 ADB 鍚姩銆?3. 鎷旀帀 USB/Type-C 鍚庯紝agentd 鏄惁浠嶄繚鎸?WebSocket 杩炴帴銆?4. 鏈€鏂扮湡瀹為鏉愬満鏅浘鐗囨槸鍚︽竻妤氭媿鍒扮暘鑼勫拰楦¤泲銆?5. HUD 涓枃鏄惁鍦ㄧ幇鍦哄厜绾夸笅鍙銆?6. TTS 涓枃鏄惁鍦ㄧ幇鍦虹幆澧冧腑鍚緱娓呮銆?7. 宸︿晶瀹炰綋閿槸鍚︽瘡鎸変竴娆″彧鎺ㄨ繘涓€姝ワ紝鏃犺繛璺炽€佹棤鏃犲弽搴斻€?8. `summary.md` 鏄惁鍦ㄧ湡瀹為鏉愬満鏅笅鐢熸垚 `MANUAL_DEMO_OK`銆?9. 鏄惁闇€瑕佽ˉ鍏?`FIELD_DEMO_RUNBOOK.md`銆乣INPUT_EVENT1_BUTTON_NOTE.md` 鍜屼竴閿惎鍔ㄨ剼鏈€?10. 鏄惁闇€瑕佺粺涓€淇 Windows 鏂囦欢璇诲彇鏃剁殑涓枃涔辩爜鏄剧ず闂銆?