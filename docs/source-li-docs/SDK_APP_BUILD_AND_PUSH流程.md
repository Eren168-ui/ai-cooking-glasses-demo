# SDK APP BUILD AND PUSH 娴佺▼

鏈枃鍥哄畾鈥滄妸 SDK 绀轰緥/娴嬭瘯绋嬪簭缂栬瘧鎴愮溂闀滃彲杩愯 APP锛屽苟鎺ㄥ叆鐪奸暅杩愯鈥濈殑浜哄伐娴佺▼銆傚悗缁笉瑕佺粫杩?SDK锛屼笉瑕佺敤鏃х殑 ADB 涓存椂鍛戒护鏇夸唬 SDK APP 鏍搁獙銆?
## 褰撳墠璺緞

- Windows 椤圭洰鐩綍锛歚C:\Users\Lenovo\Documents\Codex\2026-06-26\li`
- SDK 婧愮爜鐩綍锛歚D:\openglasses\OpenSource-Ai-Glasses\SDK\ai_glass_sdk`
- CentOS 缂栬瘧鐩綍锛歚/home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk`
- 鐪奸暅 APP 鐩綍锛歚/userdata/sdk_examples/build`
- Windows ADB锛歚C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe`

## 1. 鎵撳紑铏氭嫙鏈哄苟纭 IP

鍦?CentOS 閲屾墽琛岋細

```bash
hostname -I
```

纭浠婂ぉ鐨勮櫄鎷熸満 IP銆傛槰澶╂姤鍛婇噷鐢ㄨ繃鐨?IP 鏄?`<private_ip>`锛屼絾铏氭嫙鏈?IP 鍙兘姣忓ぉ鍙樺寲锛屾墍浠ユ瘡娆″紑濮嬪墠閮借閲嶆柊纭銆?
鍦?Windows 閲岀‘璁?SSH 鑳借繛鎺ワ細

```powershell
ssh <vm_user>@<铏氭嫙鏈篒P>
```

## 2. 纭浜ゅ弶缂栬瘧鍣?
鍦?CentOS 閲屾墽琛岋細

```bash
source ~/.bashrc
which arm-rockchip831-linux-uclibcgnueabihf-gcc
arm-rockchip831-linux-uclibcgnueabihf-gcc -dumpmachine
arm-rockchip831-linux-uclibcgnueabihf-gcc --version | head -1
```

姝ｇ‘缁撴灉搴斿寘鍚細

```text
arm-rockchip831-linux-uclibcgnueabihf
```

濡傛灉杈撳嚭鏄?`x86_64`锛岃鏄庣紪璇戝嚭鏉ヤ笉鑳藉湪鐪奸暅涓婅繍琛屻€?
## 3. 缂栬瘧 SDK examples / probe app

鏅€?example锛?
```bash
cd /home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples/audio_play_example
make clean
make V=1
```

BLE glasses demo锛?
```bash
cd /home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples/bluetooth_demo/ble_demo/glasses
make clean
make V=1
```

鏈伐浣滃尯宸叉湁鎵归噺鏋勫缓鑴氭湰锛?
```powershell
cd C:\Users\Lenovo\Documents\Codex\2026-06-26\li
$env:GLASS_VM_PASSWORD='<瀵嗙爜>'
python tools\remote_sdk_build.py
Remove-Item Env:GLASS_VM_PASSWORD
```

## 4. 楠岃瘉缂栬瘧浜х墿鏋舵瀯

鍦?CentOS 閲屾墽琛岋細

```bash
cd /home/<vm_user>/aiglass_setup/sdk_build/ai_glass_sdk/examples
find build -maxdepth 1 -type f -exec file {} \; | sort
```

姣忎釜鍙墽琛屾枃浠堕兘搴旇鏄細

```text
ELF 32-bit LSB executable, ARM
```

## 5. 纭 Windows ADB 鐪嬪埌鐪奸暅

USB 杩炴帴鐪奸暅鍚庯紝鍦?Windows 鎵ц锛?
```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe devices -l
```

蹇呴』鐪嬪埌绫讳技 `O1_E` 鐨勮澶囧湪绾匡紝鎵嶈兘 push / run銆?
褰撳墠娉ㄦ剰锛?026-06-28 鍒濇妫€鏌ユ椂 `adb devices -l` 鍙樉绀虹┖鍒楄〃锛涢噸鍚?ADB server 鍚庡凡鎭㈠鍦ㄧ嚎锛岃澶囦负 `1fc596d25120cf7e product:osaig_glass model:O1_E device:o1e`銆傚鏋滃悗缁張涓虹┖鍒楄〃锛岄渶瑕侀噸鏂版彃鎷?USB銆佺‘璁ょ溂闀?USB 璋冭瘯/鎺堟潈銆佹垨鎹㈢嚎/鎺ュ彛鍚庡啀缁х画鎺ㄩ€併€?
## 6. 鎺ㄩ€佸埌鐪奸暅

```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe push C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\sdk_examples_deploy\. /userdata/sdk_examples/
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe shell "chmod +x /userdata/sdk_examples/build/* && ls -l /userdata/sdk_examples/build"
```

宸叉帹閫佽繃鐨?APP锛?
- `audio_play_example`
- `ble_demo`
- `camera_capture_example`
- `disable_aicore_physical_actions_example`
- `gpio_example`
- `http_example`
- `media_resource_control`
- `query_aicore_physical_actions_example`
- `record_audio_example`
- `text_event_client`
- `ws_example`
- `display_probe`

## 7. 鍦ㄧ溂闀滅杩愯

杩涘叆 APP 鐩綍锛?
```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe shell
cd /userdata/sdk_examples/build
```

甯哥敤娴嬭瘯锛?
```sh
./camera_capture_example /tmp/sdk_camera_test
./audio_play_example -t "鍘ㄦ埧鍔╂墜宸插惎鍔? -v 70 -F
./audio_play_example -f /userdata/sdk_examples/sdk_test_tone_48k_s16_mono.pcm -r 48000 -c 1 -b 16 -v 80 -F
(sleep 6; echo) | ./record_audio_example
./gpio_example
./text_event_client
./http_example http://example.com/
./ws_example
./media_resource_control
./ble_demo
```

## 8. 鎷夊洖鏃ュ織鍜屾枃浠?
绀轰緥锛氭媺鍥?camera 鍥剧墖锛?
```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe pull /tmp/sdk_camera_test/capture_001.jpg C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\sdk_test_results\capture_001.jpg
```

绀轰緥锛氭媺鍥炲綍闊筹細

```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe pull /tmp/my_recording.pcm C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\sdk_test_results\my_recording.pcm
```

## 9. 浜哄伐纭

AI 鏃ュ織閲岀殑 PASS 鍙兘璇佹槑鈥滃懡浠よ窇杩団€濄€傛帴 demo 鍓嶅繀椤讳汉宸ョ‘璁わ細

- camera锛氭墦寮€鍥剧墖锛岀‘璁ゆ槸鐪奸暅褰撳墠鐪嬪埌鐨勭湡瀹炵敾闈€?- TTS锛氫汉鑰崇‘璁ょ溂闀滅湡鐨勮鍑鸿緭鍏ユ枃瀛椼€?- PCM audio锛氫汉鑰崇‘璁ゆ祴璇曢煶鑳藉惉鍒般€?- button/GPIO锛氫汉鎵嬫寜鐪奸暅瀹炰綋閿紝纭缁堢鍑虹幇 press/release銆?- HUD/display锛氫汉鐪肩‘璁ょ溂闀?HUD 涓婄湡鐨勬樉绀?`AI OK`銆?
璇佹嵁鎶ュ憡浣嶇疆锛?
- `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\SDK_EXAMPLES_BUILD_REPORT.md`
- `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\SDK_RUNTIME_TEST_REPORT.md`
- `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\sdk_test_results`
