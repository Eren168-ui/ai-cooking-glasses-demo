# 鏃ュ織绯荤粺API - 浣跨敤鎸囧崡

涓枃鐗堟湰 | [English Version](Log_API.en.md)

> **鐗堟湰**: v1.0 | **鏃ユ湡**: 2025-10-27 | **鐘舵€?*: 鉁?鐢熶骇灏辩华

---

## 馃摉 鐩綍

- [蹇€熷紑濮媇(#蹇€熷紑濮?
- [API鍙傝€僝(#浜宎pi鍙傝€?
- [浣跨敤绀轰緥](#涓変娇鐢ㄧず渚?
- [闆嗘垚鏂规硶](#鍥涢泦鎴愭柟娉?
- [杈撳嚭鏍煎紡](#浜旇緭鍑烘牸寮?
- [娉ㄦ剰浜嬮」](#鍏敞鎰忎簨椤?

---

## 馃殌 蹇€熷紑濮?

### 鍔熻兘绠€浠?

缁熶竴鐨勬棩蹇楄緭鍑虹郴缁燂紝涓烘墍鏈夋棩蹇楄嚜鍔ㄦ坊鍔?*姣绾х簿纭椂闂存埑**銆傛敮鎸佷俊鎭€侀敊璇€佽皟璇曘€佽鍛婂洓绉嶆棩蹇楃骇鍒€?

### 涓昏鐗规€?

- 鉁?**姣绾ф椂闂存埑** - 绮剧‘鍒版绉掔殑鏃堕棿璁板綍锛堟牸寮忥細`YYYY-MM-DD HH:MM:SS.mmm`锛?
- 鉁?**澶氭棩蹇楃骇鍒?* - 鏀寔 info銆乪rror銆乨ebug銆亀arn 鍥涚绾у埆
- 鉁?**浣跨敤绠€鍗?* - API 涓?printf 瀹屽叏涓€鑷达紝鏃犲涔犳垚鏈?
- 鉁?**鏃犵紪鐮侀棶棰?* - 鐩存帴浣跨敤 vprintf锛屾敮鎸佷腑鏂囥€乪moji 绛夋墍鏈夊瓧绗?
- 鉁?**闆朵緷璧?* - 浠呬緷璧栨爣鍑咰搴擄紝鏃犲閮ㄤ緷璧?
- 鉁?**绾跨▼瀹夊叏** - 鍩轰簬鏍囧噯杈撳嚭锛岀嚎绋嬪畨鍏?

### 鏈€灏忕ず渚?

```c
#include "ai_log.h"

int main() {
    log_info("鉁?绋嬪簭鍚姩鎴愬姛\n");
    log_error("鉂?杩炴帴澶辫触: %s\n", "Connection refused");
    log_debug("馃摗 鏀跺埌鏁版嵁: %d 瀛楄妭\n", 1024);
    log_warn("鈿狅笍  鍐呭瓨浣跨敤鐜? %d%%\n", 85);
    return 0;
}
```

**杈撳嚭鏁堟灉**锛?
```
[2025-10-27 14:23:45.123] 鉁?绋嬪簭鍚姩鎴愬姛
[2025-10-27 14:23:45.456] 鉂?杩炴帴澶辫触: Connection refused
[2025-10-27 14:23:45.789] 馃摗 鏀跺埌鏁版嵁: 1024 瀛楄妭
[2025-10-27 14:23:46.012] 鈿狅笍  鍐呭瓨浣跨敤鐜? 85%
```

---

## 浜屻€丄PI鍙傝€?

### 2.1 澶存枃浠?

```c
#include "ai_log.h"
```

**澶存枃浠惰矾寰?*: `ai_glass_sdk/include/ai_log.h`

### 2.2 鏃ュ織鍑芥暟

#### `log_info()` - 淇℃伅鏃ュ織

```c
void log_info(const char *fmt, ...);
```

**鍔熻兘**: 杈撳嚭淇℃伅绾у埆鐨勬棩蹇?

**鍙傛暟**:
- `fmt` - 鏍煎紡鍖栧瓧绗︿覆锛堜笌 printf 鏍煎紡瀹屽叏鐩稿悓锛?
- `...` - 鍙彉鍙傛暟鍒楄〃

**绀轰緥**:
```c
log_info("鉁?闊抽鎾斁鎴愬姛\n");
log_info("杩炴帴鍒版湇鍔″櫒: %s:%d\n", "<private_ip>", 8080);
log_info("澶勭悊瀹屾垚锛屽叡 %d 涓枃浠禱n", file_count);
```

---

#### `log_error()` - 閿欒鏃ュ織

```c
void log_error(const char *fmt, ...);
```

**鍔熻兘**: 杈撳嚭閿欒绾у埆鐨勬棩蹇?

**鍙傛暟**:
- `fmt` - 鏍煎紡鍖栧瓧绗︿覆锛堜笌 printf 鏍煎紡瀹屽叏鐩稿悓锛?
- `...` - 鍙彉鍙傛暟鍒楄〃

**绀轰緥**:
```c
log_error("鉂?鏂囦欢鎵撳紑澶辫触: %s\n", strerror(errno));
log_error("鍐呭瓨鍒嗛厤澶辫触锛岄渶瑕?%zu 瀛楄妭\n", required_size);
log_error("Socket杩炴帴瓒呮椂\n");
```

---

#### `log_debug()` - 璋冭瘯鏃ュ織

```c
void log_debug(const char *fmt, ...);
```

**鍔熻兘**: 杈撳嚭璋冭瘯绾у埆鐨勬棩蹇?

**鍙傛暟**:
- `fmt` - 鏍煎紡鍖栧瓧绗︿覆锛堜笌 printf 鏍煎紡瀹屽叏鐩稿悓锛?
- `...` - 鍙彉鍙傛暟鍒楄〃

**绀轰緥**:
```c
log_debug("馃摗 鏀跺埌娑堟伅: 绫诲瀷=%d, 闀垮害=%d\n", msg_type, msg_len);
log_debug("鍐呴儴鐘舵€? state=%d, retry=%d\n", current_state, retry_count);
log_debug("鎬ц兘缁熻: 鑰楁椂 %ld ms\n", elapsed_time);
```

---

#### `log_warn()` - 璀﹀憡鏃ュ織

```c
void log_warn(const char *fmt, ...);
```

**鍔熻兘**: 杈撳嚭璀﹀憡绾у埆鐨勬棩蹇?

**鍙傛暟**:
- `fmt` - 鏍煎紡鍖栧瓧绗︿覆锛堜笌 printf 鏍煎紡瀹屽叏鐩稿悓锛?
- `...` - 鍙彉鍙傛暟鍒楄〃

**绀轰緥**:
```c
log_warn("鈿狅笍  缂撳啿鍖轰娇鐢ㄧ巼杩囬珮: %d%%\n", usage_percent);
log_warn("妫€娴嬪埌缃戠粶寤惰繜: %d ms\n", latency);
log_warn("閰嶇疆鏂囦欢涓嶅瓨鍦紝浣跨敤榛樿閰嶇疆\n");
```

---

## 涓夈€佷娇鐢ㄧず渚?

### 3.1 鏇挎崲鐜版湁 printf

**鏇挎崲鍓?*:
```c
printf("鉁?[AUDIO_PLAYER] 闊抽鎾斁鍣ㄥ垱寤烘垚鍔焅n");
printf("鉂?[TTS_CACHE] 鍒涘缓Socket澶辫触: %s\n", strerror(errno));
printf("馃摗 [DEBUG-SELECT] 寮€濮嬬瓑寰卻ocket鏁版嵁...\n");
```

**鏇挎崲鍚?*:
```c
log_info("鉁?[AUDIO_PLAYER] 闊抽鎾斁鍣ㄥ垱寤烘垚鍔焅n");
log_error("鉂?[TTS_CACHE] 鍒涘缓Socket澶辫触: %s\n", strerror(errno));
log_debug("馃摗 [DEBUG-SELECT] 寮€濮嬬瓑寰卻ocket鏁版嵁...\n");
```

### 3.2 瀹屾暣鐨勫鎴风绋嬪簭绀轰緥

```c
#include "ai_log.h"
#include "ai_audio.h"
#include <errno.h>
#include <string.h>

int main() {
    ai_audio_client_t client;
    int ret;

    log_info("=== 闊抽瀹㈡埛绔惎鍔?===\n");

    // 鍒濆鍖栧鎴风
    ret = ai_audio_init(&client);
    if (ret != 0) {
        log_error("鉂?鍒濆鍖栧け璐? 閿欒鐮?%d\n", ret);
        return -1;
    }
    log_info("鉁?瀹㈡埛绔垵濮嬪寲鎴愬姛\n");

    // 鎾斁闊抽
    log_info("寮€濮嬫挱鏀鹃煶棰戞枃浠?..\n");
    ret = ai_audio_play(&client, "/tmp/test.pcm", 80, 48000, 2, 16, 0);
    if (ret != 0) {
        log_error("鉂?鎾斁澶辫触: %s\n", ai_audio_get_error_string(ret));
        ai_audio_cleanup(&client);
        return -1;
    }
    log_info("鉁?闊抽鎾斁鎴愬姛\n");

    // 娓呯悊璧勬簮
    ai_audio_cleanup(&client);
    log_info("=== 绋嬪簭姝ｅ父閫€鍑?===\n");

    return 0;
}
```

**杈撳嚭鏁堟灉**:
```
[2025-10-27 14:23:45.001] === 闊抽瀹㈡埛绔惎鍔?===
[2025-10-27 14:23:45.015] 鉁?瀹㈡埛绔垵濮嬪寲鎴愬姛
[2025-10-27 14:23:45.018] 寮€濮嬫挱鏀鹃煶棰戞枃浠?..
[2025-10-27 14:23:46.123] 鉁?闊抽鎾斁鎴愬姛
[2025-10-27 14:23:46.125] === 绋嬪簭姝ｅ父閫€鍑?===
```

### 3.3 鎬ц兘璋冭瘯绀轰緥

```c
#include "ai_log.h"
#include <sys/time.h>

long get_time_ms() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec * 1000 + tv.tv_usec / 1000;
}

void process_data(const char *data, size_t len) {
    long start = get_time_ms();

    log_debug("寮€濮嬪鐞嗘暟鎹? %zu 瀛楄妭\n", len);

    // 澶勭悊鏁版嵁...

    long elapsed = get_time_ms() - start;
    if (elapsed > 100) {
        log_warn("鈿狅笍  澶勭悊鑰楁椂杩囬暱: %ld ms\n", elapsed);
    } else {
        log_debug("澶勭悊瀹屾垚: %ld ms\n", elapsed);
    }
}
```

### 3.4 閿欒澶勭悊绀轰緥

```c
#include "ai_log.h"
#include <errno.h>
#include <string.h>
#include <fcntl.h>

int open_config_file(const char *path) {
    log_debug("灏濊瘯鎵撳紑閰嶇疆鏂囦欢: %s\n", path);

    int fd = open(path, O_RDONLY);
    if (fd < 0) {
        log_error("鉂?鎵撳紑閰嶇疆鏂囦欢澶辫触: %s (閿欒: %s)\n",
                  path, strerror(errno));
        return -1;
    }

    log_info("鉁?閰嶇疆鏂囦欢鎵撳紑鎴愬姛: %s (fd=%d)\n", path, fd);
    return fd;
}
```

---

## 鍥涖€侀泦鎴愭柟娉?

### 4.1 SDK 搴撳凡鍖呭惈鏃ュ織绯荤粺

鏃ュ織绯荤粺宸茬粡缂栬瘧鍒?AI Glass SDK 搴撲腑锛屾棤闇€棰濆缂栬瘧銆?

**搴撴枃浠?*:
- 闈欐€佸簱: `ai_glass_sdk/lib/libai_glass_sdk.a`
- 鍔ㄦ€佸簱: `ai_glass_sdk/lib/libai_glass_sdk.so`

### 4.2 缂栬瘧鑷繁鐨勭▼搴?

#### 閾炬帴 SDK 搴?

```bash
arm-rockchip831-linux-uclibcgnueabihf-gcc \
    -o my_app my_app.c \
    -I/path/to/ai_glass_sdk/include \
    -L/path/to/ai_glass_sdk/lib \
    -lai_glass_sdk \
    -lpthread -lrt
```

### 4.3 鍦ㄩ」鐩腑浣跨敤

**姝ラ**:
1. 鍖呭惈澶存枃浠? `#include "ai_log.h"`
2. 浣跨敤鏃ュ織鍑芥暟: `log_info()`, `log_error()` 绛?
3. 缂栬瘧鏃堕摼鎺?SDK 搴?

**娉ㄦ剰**: 鏈嶅姟绔拰瀹㈡埛绔兘鍙互浣跨敤鏃ュ織绯荤粺銆?

---

## 浜斻€佽緭鍑烘牸寮?

### 5.1 鏃堕棿鎴虫牸寮?

```
[YYYY-MM-DD HH:MM:SS.mmm] 鏃ュ織鍐呭
```

**璇存槑**:
- `YYYY-MM-DD` - 骞存湀鏃?
- `HH:MM:SS` - 鏃跺垎绉掞紙24灏忔椂鍒讹級
- `mmm` - 姣锛?00-999锛?

### 5.2 绀轰緥杈撳嚭

```
[2025-10-27 14:23:45.123] 鉁?绋嬪簭鍚姩鎴愬姛
[2025-10-27 14:23:45.456] 杩炴帴鍒版湇鍔″櫒: <private_ip>:8080
[2025-10-27 14:23:46.789] 馃摗 鏀跺埌鍝嶅簲: 1024 瀛楄妭
[2025-10-27 14:23:47.012] 鉂?瑙ｆ瀽澶辫触: Invalid JSON
[2025-10-27 14:23:47.234] 閲嶈瘯涓?.. (1/3)
```

### 5.3 鏃堕棿绮惧害

- **绮惧害**: 姣绾э紙1ms锛?
- **瀹炵幇**: 浣跨敤 `clock_gettime(CLOCK_REALTIME)` 鑾峰彇绾崇绾ф椂闂?
- **鏃跺尯**: 鏈湴鏃跺尯锛堜娇鐢?`localtime_r` 杞崲锛?

---

## 鍏€佹敞鎰忎簨椤?

### 6.1 瀛楃缂栫爜

鉁?**瀹屽叏鍏煎鍘熸湁 printf 鐨勭紪鐮佹柟寮?*
- 鏀寔涓枃銆佽嫳鏂囥€乪moji 绛夋墍鏈夊瓧绗?
- 涓嶅仛浠讳綍缂栫爜杞崲
- 涓嶄細閫犳垚涔辩爜闂

**鍘熺悊**: 浣跨敤 `vprintf()` 鐩存帴杈撳嚭锛屽彧鍦ㄥ墠闈㈡坊鍔犳椂闂存埑瀛楃涓层€?

### 6.2 绾跨▼瀹夊叏

鉁?**鍩烘湰绾跨▼瀹夊叏**
- `printf()` 鏈韩鏄嚎绋嬪畨鍏ㄧ殑锛堟湁鍐呴儴閿侊級
- 澶氱嚎绋嬭皟鐢ㄦ棩蹇楀嚱鏁颁笉浼氬鑷村穿婧?
- 浣嗗悓涓€鏃跺埢澶氫釜绾跨▼杈撳嚭鍙兘浜ら敊锛堣繖鏄?printf 鐨勬甯歌涓猴級

### 6.3 鎬ц兘寮€閿€

**鏃堕棿寮€閿€**:
- 姣忔鏃ュ織璋冪敤澧炲姞绾?**1-2 寰**锛堣幏鍙栨椂闂存埑锛?
- 瀵逛簬宓屽叆寮忕郴缁熸潵璇村紑閿€寰堝皬

**寤鸿**:
- 鍦ㄦ€ц兘鍏抽敭璺緞涓婏紝鍙互鍑忓皯 `log_debug()` 璋冪敤
- 姝ｅ父鐨?`log_info()` 鍜?`log_error()` 寮€閿€鍙拷鐣?

### 6.4 杈撳嚭鐩爣

褰撳墠鎵€鏈夋棩蹇楄緭鍑哄埌 **鏍囧噯杈撳嚭锛坰tdout锛?*銆?

**鏈潵鍙墿灞?*:
- 杈撳嚭鍒版枃浠?
- 杈撳嚭鍒?syslog
- 鍔ㄦ€佹帶鍒舵棩蹇楃骇鍒?
- 娣诲姞鏃ュ織杩囨护

### 6.5 涓庣幇鏈変唬鐮侀泦鎴?

**骞虫粦鏇挎崲**:
1. 鍏堢紪璇戞棩蹇楃郴缁燂紙宸插畬鎴愶級
2. 鍦ㄩ渶瑕佺殑鏂囦欢涓?`#include "ai_log.h"`
3. 閫愭灏?`printf()` 鏇挎崲涓?`log_info()` 绛?
4. 鍙互娓愯繘寮忔浛鎹紝鏂版棫浠ｇ爜鍙互鍏卞瓨

**鏇挎崲寤鸿**:
- 鉁?鎴愬姛銆佸畬鎴愮被淇℃伅 鈫?`log_info()`
- 鉂?閿欒銆佸け璐ョ被淇℃伅 鈫?`log_error()`
- 馃摗 璋冭瘯銆佹€ц兘绫讳俊鎭?鈫?`log_debug()`
- 鈿狅笍  璀﹀憡銆佹彁绀虹被淇℃伅 鈫?`log_warn()`

### 6.6 鏍煎紡鍖栧瓧绗︿覆

**瀹屽叏鍏煎 printf 鏍煎紡**:
```c
// 瀛楃涓?
log_info("娑堟伅: %s\n", str);

// 鏁存暟
log_info("璁℃暟: %d, 澶у皬: %zu\n", count, size);

// 鍗佸叚杩涘埗
log_debug("鍦板潃: 0x%p, 鍊? 0x%08X\n", ptr, value);

// 娴偣鏁?
log_info("杩涘害: %.2f%%\n", progress);
```

---

## 涓冦€佸父瑙侀棶棰?

### Q1: 鏃堕棿鎴充細涓嶄細褰卞搷鎬ц兘锛?

**绛?*: 寮€閿€鏋佸皬锛?-2寰锛夛紝瀵瑰祵鍏ュ紡绯荤粺褰卞搷鍙拷鐣ャ€?

### Q2: 鏀寔涓枃鍜?emoji 鍚楋紵

**绛?*: 瀹屽叏鏀寔銆傛棩蹇楃郴缁熶笉鍋氱紪鐮佽浆鎹紝鍘熸牱杈撳嚭銆?

### Q3: 鍙互鍏抽棴鏌愪釜绾у埆鐨勬棩蹇楀悧锛?

**绛?*: 褰撳墠鐗堟湰涓嶆敮鎸併€傛湭鏉ョ増鏈彲浠ヨ€冭檻娣诲姞鏃ュ織绾у埆鎺у埗銆?

### Q4: 鏃ュ織浼氫繚瀛樺埌鏂囦欢鍚楋紵

**绛?*: 褰撳墠鐗堟湰杈撳嚭鍒版爣鍑嗚緭鍑恒€傚彲浠ラ€氳繃閲嶅畾鍚戜繚瀛橈細
```bash
./my_app > app.log 2>&1
```

### Q5: 澶氱嚎绋嬬幆澧冧笅鏃ュ織浼氫贡鍚楋紵

**绛?*: `printf()` 鏄嚎绋嬪畨鍏ㄧ殑锛屼笉浼氬穿婧冦€備絾澶氱嚎绋嬪悓鏃惰緭鍑哄彲鑳戒氦閿欙紝杩欐槸姝ｅ父鐜拌薄銆?

---

## 鍏€佺増鏈巻鍙?

### v1.0 (2025-10-27)
- 鉁?鍒濆鐗堟湰鍙戝竷
- 鉁?鏀寔姣绾ф椂闂存埑
- 鉁?鎻愪緵 info銆乪rror銆乨ebug銆亀arn 鍥涚鏃ュ織绾у埆
- 鉁?闆嗘垚鍒?AI Glass SDK 搴?

---

## 涔濄€佺浉鍏抽摼鎺?

- **涓?SDK 鏂囨。**: [AI Glass SDK README](../README.md)
- **API 澶存枃浠?*: `ai_glass_sdk/include/ai_log.h`
- **鍏朵粬 API 鏂囨。**:
  - [GPIO 瀹㈡埛绔?API](GPIO_Client_API.md)
  - [鎽勫儚澶村鎴风 API](Camera_Client_API.md)
  - [闊抽瀹㈡埛绔?API](Audio_Client_API.md)

---

*鏈€鍚庢洿鏂帮細2025-10-27*
