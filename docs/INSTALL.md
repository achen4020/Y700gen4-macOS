# 安装说明（TB322FC，512 GB）

本文按顺序写给执行安装的 AI 助手和机主。先读 [AGENTS.md](../AGENTS.md)。命令都在仓库根目录运行，`$SN` 是平板序列号（`adb devices` 可见），先执行 `export SN=你的序列号`。

## 可信程度

各步骤来自一台平板的实际操作记录，顺序经过整理，**没有在空白机器上整体走通**。标注如下：

- **实测**：在原机上成功执行过
- **未复验**：由记录整理或改写，没有按现在的写法在平板上执行过

| 与原机的差别 | 说明 |
|---|---|
| 首次缩小 `userdata` | 原机在使用本项目之前就分好了 300 GiB，当时的写入工具不在仓库里。见第 7 步，**未复验** |
| 首次安装就用 27.3.1 | 原机先装 27.3，后来原地升级到 27.3.1。直接安装 27.3.1 系统盘**未复验** |
| 脚本路径 | 脚本移到了 `scripts/`，镜像摘要改为记录在 `out/pins.json`。引导镜像、分区表和写入工具已离线核对，输出与原机一致（分区表的随机编号除外） |

## 风险

使用后果由机主自行承担，开始前先阅读[免责声明](../DISCLAIMER.md)。

- 解锁 bootloader 会**失去联想保修、清空数据且不可恢复**，见[第 0 步](#0-解锁和-root)
- 第 7 步**再次清空 Android 用户数据**（照片、应用、文件），先备份到平板以外的地方
- 第 7、8 步写分区表，出错可能要用 9008 模式和原厂包救砖。没有把握就不要做
- 默认账户和密码是上游公开的，且自动登录。首次进入 macOS 后应立即修改
- 默认构建打开 USB 调试 root 终端，连接的电脑可以完全控制平板。只接可信电脑，稳定后按[第 10 步](#10-验证与收尾)关闭

## 准备

- Apple Silicon Mac、Docker Desktop（内存建议 8 GB 以上）、`adb`、`fastboot`、Python 3.11 以上、带 macOS 26.2 SDK 的 Xcode 命令行工具
- 足够的磁盘空间。两个系统版本的 Apple 文件和系统盘各占几十 GB，建议预留 150 GB（估计值）
- 平板**已解锁、已 root**（见第 0 步），运行 Android 16 的 B 槽，电量充足

构建命令大多接了 `| tee`，会掩盖退出码。先在 shell 里执行 `set -o pipefail`，每一步成功后再做下一步。

## 0. 解锁和 root

已经解锁并取得 root 的平板跳到第 1 步。本节根据联想和 KernelSU 的官方说明整理。原机在使用本项目之前就已解锁，没有留下操作记录，因此本节**未复验**，有出入时以官方页面和联想邮件为准。

### 解锁的后果

以下来自[联想官网解锁页面](https://www.zui.com/iunlock)（2026-12-29 查看）：

- **失去保修**：不再适用联想保修政策，不再享受免费维修和退换货
- **不可恢复**：解锁过程不可逆，设备无法恢复到锁定状态
- **清空数据**：删除全部应用、数据和设置
- **不能再用系统更新**：无法通过 FOTA 升级到最新的 ZUI
- **风险自负**：安装非官方系统可能导致设备无法正常工作，甚至过热损坏硬件，联想不承担责任

据此推断，以及 Android 设备的一般情况（未向联想求证，也未逐项测试）：

- 之后屏幕、电池、主板等故障很可能都要自费维修，即使与刷机无关。刷回原厂系统也不会恢复保修
- 启动时会显示已解锁的警告。拿到平板的人可以刷入其他系统，不要存放敏感数据
- 银行、支付、部分游戏和版权视频应用可能拒绝运行或降低画质
- **不要尝试重新上锁。** 系统被改动后上锁，可能导致平板无法启动

### 申请和解锁

由机主本人操作：

1. 备份平板上的全部数据，确认能接受以上后果
2. 在[联想官网解锁页面](https://www.zui.com/iunlock)选择“Lenovo平板”，登录联想账号，提交序列号和邮箱。页面注明拯救者系列填序列号后 8 位
3. 等待邮件中的解锁文件 `sn.img`。新上市的设备可能还不能申请，部分设备可能不支持。一个账号每年最多申请三台。QQ 邮箱可能拦截邮件，Gmail 可能收不到
4. 按联想的平板教程解锁：

```sh
adb reboot bootloader
fastboot flash unlock sn.img
fastboot oem unlock-go          # 执行后立即清空数据并重启，约 3–5 分钟
```

解锁文件按序列号申请，不要使用别人的文件，也不要公开自己的。解锁后重新完成 Android 初始化并打开 USB 调试。

### 获取 root

原机使用 KernelSU，按[官方安装说明](https://kernelsu.org/zh_CN/guide/installation.html)操作。要点：

- 使用 **LKM 模式**，只修补 `init_boot`，不替换内核。第 2 步要求 `boot_b` 是未改动的原厂镜像
- 修补的 `init_boot` 必须来自与平板当前版本完全一致的原厂包。先保存原文件，出问题时可以刷回
- 只刷当前使用的 `_b` 槽
- 在管理器里给 Shell（`com.android.shell`）授权，否则 `adb shell su` 会失败

## 1. 只读检查

```sh
adb -s $SN shell 'getprop ro.product.model; getprop ro.boot.slot_suffix; getprop ro.build.version.incremental; getprop ro.boot.flash.locked; getprop ro.boot.verifiedbootstate'
adb -s $SN shell "su -c 'id; blockdev --getsize64 /dev/block/sda; ls -l /dev/block/by-name/ | grep -E \"userdata|unixnu|macos\"; cat /sys/devices/soc0/soc_id'"
```

**先看解锁状态**：`ro.boot.flash.locked` 应为 `0`，`ro.boot.verifiedbootstate` 应为 `orange`。不是就停下来，回到第 0 步。

其余应为 `TB322FC`、`_b`、`uid=0`、`507376566272`、soc_id `639`。根据分区决定从哪里开始：

| 现状 | 起点 |
|---|---|
| 只有 `userdata`，没有 `unixnu`、`macos*` | 从第 2 步完整执行 |
| 有 300 GiB 的 `unixnu`（扇区 45227776–123870975） | 跳过第 7 步。里面原有的系统会被覆盖 |
| 已有 `macos_esp`、`macos_nvram`、`macos` | 已经装过，只更新启动文件，见第 9 步 |
| 其他布局 | 停止，本仓库的脚本不适用 |

## 2. 备份

```sh
umask 077; mkdir -p out/step3/{stock,backup} out/step4/backup logs/step3
adb -s $SN exec-out "su -c 'dd if=/dev/block/sda bs=4096 count=6 2>/dev/null'" > out/step3/stock/gpt-primary.bin
adb -s $SN exec-out "su -c 'dd if=/dev/block/sda bs=4096 skip=123871226 count=6 2>/dev/null'" > out/step3/stock/gpt-tail.bin
for p in boot_b init_boot_b vendor_boot_b recovery_b vbmeta_b vbmeta_system_b persist; do
  adb -s $SN exec-out "su -c 'cat /dev/block/by-name/$p'" > out/step4/backup/$p.bin
done
adb -s $SN shell "su -c 'cd /dev/block/by-name; sha256sum boot_b init_boot_b vendor_boot_b recovery_b vbmeta_b vbmeta_system_b persist'"
shasum -a 256 out/step4/backup/*.bin
```

- 两组摘要要一致。`persist` 正在被 Android 使用，不一致时重读一次
- 两个 `gpt-*.bin` 都应为 24576 字节
- **确认 `boot_b.bin` 是未改动的原厂镜像**，它是日后恢复启动的依据。最好与原厂包里的 `boot.img` 比较
- 把 `out/step4/backup` 和 `out/step3/stock` 再复制一份到别的磁盘。这些文件含本机信息，不要公开

## 3. 取得源码和上游文件

```sh
git clone https://github.com/miaoyu114514-coder/Y700-macOS.git src
git -C src checkout 29b27cecc430568be41aa9b692626b3a2fd43341
git -C src apply ../patches/tb322fc.patch
git clone https://github.com/yzddmr6/onepluspad-2pro-macos.git upstream-oneplus
git -C upstream-oneplus checkout 190aa67ffd3069f0e4b33e0123f2e9b8c246e615

mkdir -p src/inputs/prebuilt; cd src/inputs
git clone --branch v0.15.0 --depth 1 https://github.com/yzddmr6/onepluspad-2pro-macos.git upstream-v015
git clone --branch v1.0.0 --depth 1 https://github.com/yzddmr6/onepluspad-2pro-macos.git upstream-v100
git clone https://github.com/yzddmr6/TurnipMetal.git turnipmetal-v100
git -C turnipmetal-v100 checkout ccfdb6065efaf92800ea349ca9f4d16937202f92
git clone --branch v1.0.1 --depth 1 https://github.com/yzddmr6/onepluspad-2pro-macos.git upstream-v101
git clone --branch v1.1.0 --depth 1 https://github.com/yzddmr6/onepluspad-2pro-macos.git upstream-v110
git clone https://github.com/yzddmr6/TurnipMetal.git turnipmetal-v101
git -C turnipmetal-v101 checkout 20f51840c8c2849e208c6e60def9065c5ec51d14
git clone https://github.com/yzddmr6/TurnipMetal.git turnipmetal-v110
git -C turnipmetal-v110 checkout 39d81f482b9b9487c342f113470ca6cd59a47a90
git -C upstream-v101 rev-parse HEAD    # c19de4b5e850b762a1ce3d471b4d2b8133ddfad8
git -C upstream-v110 rev-parse HEAD    # 7e6ee045c7da64aacc8f24fb7ec8e6a7ea2e34e0
get() { v=$1; shift; gh release download "$v" -R yzddmr6/onepluspad-2pro-macos -D "prebuilt/$v" "$@"; }
get v0.14.0 -p 'erhai-prebuilt-*' -p prebuilt-manifest.json -p PREBUILT-SHA256SUMS
get v0.15.0 -p erhai-prebuilt-kernel.tar.zst -p erhai-prebuilt-userland.tar.zst
get v0.17.0 -p erhai-prebuilt-kernel.tar.zst
get v1.0.0 -p erhai-prebuilt-kernel.tar.zst -p erhai-prebuilt-userland.tar.zst
get v1.0.1 -p erhai-prebuilt-kernel.tar.zst -p erhai-prebuilt-userland.tar.zst
get v1.1.0 -p erhai-prebuilt-kernel.tar.zst
(cd prebuilt/v0.14.0 && grep -v installer.img PREBUILT-SHA256SUMS | shasum -a 256 -c -)
cd ../..
```

没有 `gh` 就从上游 Releases 页面下载同名文件。v0.15.0 及以后的归档由构建脚本核对 SHA-256。上游 v1.1.0 撤回后重新发布过，提交或摘要对不上时不要继续。

## 4. 准备本机固件

全部来自机主自己的平板或联想官方包。下列摘要是原机使用的，构建脚本会核对其中多数。**不一致就停下来，不要改锁定值**：这说明系统版本不同，需要重新评估。

| 放到 `src/` 下的位置 | 来源 | SHA-256 |
|---|---|---|
| `backups/gpu_fw/gen80000_zap.mbn` | 联想 ZUXOS **1.5.10.229** 的 vendor 分区 `/firmware/`。.294 自带的版本不匹配 | `1dc9a3f5287ee2536a2e584f7740d388c9ea015a92c65e53061e9c18ec1e2532` |
| `backups/touch_fw/novatek_ts_csot_3k_fw.bin` | 同上，**1.5.10.229** 的 vendor `/firmware/`。.294 自带的版本不匹配 | `413216d0e8738078414fa681262439ab6d1c181f02974215e0394f102fcc08dc` |
| `backups/audio/acf.bin` | 1.5.10.294 vendor `/firmware/aw882xx_acf.bin` | `9f2a14b4148c7dc4bc54f3a38d859a4939101e0e32387a626d62237b88074bb4` |
| `backups/audio/stock.acdb` | 1.5.10.294 vendor `/etc/acdbdata/sun_qrd_sku2/QRD_sun_sku2_acdb_cal.acdb` | `ae9a5451ef5262cb297e5ac613c1c41c1ca50441b2499c3d889d26f91a737371` |
| `y700-macos/firmware/vendor/erhai/Sm8750Video/vpu35_4v.mbn` | 1.5.10.294 vendor `/firmware/vpu35_4v.mbn` | `19c4538183c45fcb6ce9f5834d52bfabd123abb57adfdc8d5ec97507533efd02` |

前两个文件从联想官方的 1.5.10.229 更新包或线刷包的 vendor 分区中提取，只取文件，**不要为此给平板降级**。其余可以在 1.5.10.294 的 Android 下直接读取：

```sh
mkdir -p src/backups/{gpu_fw,touch_fw,audio,device,sensors/vendor} src/device_info src/inspect_prebuilt/boot
adb -s $SN exec-out "su -c 'cat /vendor/firmware/aw882xx_acf.bin'" > src/backups/audio/acf.bin
adb -s $SN exec-out "su -c 'cat /vendor/etc/acdbdata/sun_qrd_sku2/QRD_sun_sku2_acdb_cal.acdb'" > src/backups/audio/stock.acdb
```

设备树、传感器配置和校准（只读取得，不要外传）：

```sh
adb -s $SN exec-out "su -c 'cat /sys/firmware/fdt'" > src/device_info/live.dtb
cp out/step4/backup/persist.bin src/backups/device/persist.img
adb -s $SN exec-out "su -c 'tar -C /vendor/etc/sensors -cf - .'" | tar -C src/backups/sensors/vendor -xf -
adb -s $SN shell "su -c 'cd /sys/devices/soc0; for f in hw_platform platform_subtype platform_subtype_id platform_version soc_id revision; do echo \$f=\$(cat \$f); done'" | tr -d '\r' > src/backups/sensors/soc0.txt
```

恢复上游没有随仓库分发的输入，**然后**放入联想视频固件（顺序反了会被一加版本占位），最后生成传感器配置：

```sh
tar --zstd -xf src/inputs/prebuilt/v0.14.0/erhai-prebuilt-boot.tar.zst -C src/inspect_prebuilt/boot
(cd src && python3 prepare_vendor.py ../upstream-oneplus)
adb -s $SN exec-out "su -c 'cat /vendor/firmware/vpu35_4v.mbn'" > src/y700-macos/firmware/vendor/erhai/Sm8750Video/vpu35_4v.mbn
python3 -B src/y700_sdhc/make_y700_sensor_pack.py --vendor src/backups/sensors/vendor \
  --persist src/backups/device/persist.img --soc0 src/backups/sensors/soc0.txt --out out/step3/erhai-sensors.pack
shasum -a 256 src/backups/*fw/* src/backups/audio/* src/y700-macos/firmware/vendor/erhai/Sm8750Video/vpu35_4v.mbn
```

## 5. 构建环境和基线

`docker/build.Dockerfile` 和 `docker/cc.Dockerfile` 使用清华镜像源，其他地区可换成 Ubuntu、Debian 官方源。

```sh
docker volume create y700-build-root
docker build -t y700-fetch:local -f docker/fetch.Dockerfile docker
docker build -t y700-cc:local -f docker/cc.Dockerfile docker
docker build --platform linux/amd64 -t y700-host:local -f docker/build.Dockerfile docker
docker pull --platform linux/amd64 ghcr.io/yzddmr6/erhai-macos-build:72bd104aabefd5bd
docker tag ghcr.io/yzddmr6/erhai-macos-build:72bd104aabefd5bd erhai-macos-build:72bd104aabefd5bd
```

把源码、音频文件和 SDK 放进数据卷：

```sh
docker run --rm --platform linux/amd64 -v y700-build-root:/root -v "$PWD/src:/mac:ro" -v "$PWD/docker:/d:ro" y700-host:local sh /d/sync.sh
docker run --rm -v y700-build-root:/root -v "$PWD/src:/mac:ro" y700-fetch:local sh -c \
  'mkdir -p /root/y700-av /root/sdk && cp /mac/backups/audio/stock.acdb /root/y700-av/ && cp /mac/backups/audio/acf.bin /root/y700-av/stock.acf'
COPYFILE_DISABLE=1 tar -C /Library/Developer/CommandLineTools/SDKs --no-xattrs -cf - MacOSX26.2.sdk \
  | docker run --rm -i -v y700-build-root:/root y700-fetch:local tar -C /root/sdk -xf -
```

`docker/sync.sh` 只在第一次使用。之后改了 `src/`，用 `docker/metal.sh sync` 复制改动的文件。

从 Apple 服务器下载系统文件，脚本会解密并核对 SHA-256。构建基线要用 27.3（26C62），最终安装的是 27.3.1（26C91），**两份都要**：

```sh
fetch() { docker run --rm -v y700-build-root:/root y700-fetch:local sh -c "cp /root/project/$2 /tmp/l.toml && \
  python3 -B /root/project/y700-macos/tools/fetch-inputs.py fetch --lock /tmp/l.toml --cache /root/project/inputs/apple --source $1 --jobs 6"; }
fetch 26C62 y700-macos/pins/apple.lock.toml
fetch 26C91 y700_metal/macos-26C91/apple.lock.toml
```

依次构建（各步**实测**，写法略有整理）：

```sh
mkdir -p logs out/{boot,full,dual,step2}
# UEFI 和 Stage 0
docker run --rm --platform linux/amd64 -v y700-build-root:/root -e PYTHONDONTWRITEBYTECODE=1 erhai-macos-build:72bd104aabefd5bd \
  bash -c 'git config --global --add safe.directory "*"; cd /root/project && bash build_y700_boot.sh' 2>&1 | tee logs/uefi.log
# 解开 v0.14.0 预编译对象，打触控、ADSP、GPU、蓝牙补丁
docker/host.sh y700-unpack 'python3 /d/unpack.py' 2>&1 | tee logs/unpack.log
docker/host.sh y700-patch 'python3 patch_y700_touch.py && python3 patch_y700_gpu_bt.py' 2>&1 | tee logs/patch.log
# 27.3 基础系统，双 USB-C，联想视频固件与充电补丁，完整基线
docker/host.sh y700-base '. /d/layout.env; python3 build_y700_macos.py' 2>&1 | tee logs/base.log
docker/host.sh y700-dual 'bash y700_dual/build.sh' 2>&1 | tee logs/dual.log
docker/host.sh y700-pv 'python3 -B patch_tb322fc_power_video.py' 2>&1 | tee logs/power-video.log
docker/full.sh 2>&1 | tee logs/full.log
# 27.3.1 系统盘
docker/metal.sh system 2>&1 | tee logs/system.log
```

取出后面要用的文件，并合成只含 UEFI 的引导镜像：

```sh
docker run --rm -v y700-build-root:/root:ro -v "$PWD/out:/o" y700-fetch:local sh -ec '
  cp /root/project/out/boot/*.* /o/boot/; cp /root/y700-build/UniXNU.efi /o/full/; C=/root/y700-combined
  cp $C/BOOT.BIN $C/boot-esp-persistent.img /root/y700-build/UniXNU.efi /o/dual/
  python3 -B /root/project/y700-macos/tools/boot-hook.py --no-android --stage0 /root/y700-build/stage0.bin --uefi $C/boot-esp-persistent.img -o /o/step2/uefi-only.img'
```

## 6. 构建启动文件

几种组合都配 27.3.1 系统盘，可以互相替换。建议先用稳妥版，再做一个较新的以便切换。

| 名称 `V` | 内容 | `Y700_KERNEL` |
|---|---|---|
| `metal-m2731`（稳妥） | v0.15.0 驱动 + v0.17.0 内核，在原机上检查的项目最多 | `v0.17.0` |
| `metal-v101`（较新） | 再换上 v1.0.1 的内核、图形、视频、温控、存储驱动和 `awdl0` 修复。原机连续运行约 16.7 小时（大部分时间在睡眠），没有自动重启 | `v1.0.1` |
| `metal-v110`（最新） | 在 `metal-v101` 上换 v1.1.0 的内核、图形、存储驱动。原机连续运行 25.5 小时，没有自动重启 | `v1.1.0` |

2026-12-31 起，补丁里的显示驱动对以上所有组合都加入了[静止画面降到 30 Hz](NOTES.md#静止画面降到-30-hz)，默认关闭。原机只在 v1.1.0 组合上运行过带这项改动的版本，表中的运行记录都来自加入之前。

`Y700_KERNEL=v1.0.0` 仍可构建，但出现过一次自动重启，不建议使用。

```sh
export V=metal-m2731 Y700_KERNEL=v0.17.0
export Y700_METAL_STAGE=/root/y700-port/$V Y700_VOLUMES=/root/y700-build-2731/desktop/volumes
for s in sync apps stage link pack check; do docker/metal.sh $s 2>&1 | tee logs/$V-$s.log || break; done
mkdir -p out/$V
docker run --rm -v y700-build-root:/root:ro -v "$PWD/out/$V:/o" y700-fetch:local cp /root/project/y700_metal/candidate/BOOT.BIN /o/
python3 scripts/check_no_old_pin.py out/$V/BOOT.BIN
```

- `check` 里的 `gpu-device` 要超过 6 GB 内存，在 8 GB 的 Docker 虚拟机里可能被强制结束。改用 `sh tests/gpu-device/run.sh` 单独运行
- 不想打开 USB 调试终端时，`pack` 前设 `Y700_USB_SHELL=0`。首次安装建议保留，否则出问题时没有调试入口

生成本机身份文件（只做一次，重装沿用，不要外传）和启动分区镜像：

```sh
[ -e out/step3/IDENTITY.BIN ] || python3 -B -c "import runpy; m=runpy.run_path('src/y700-macos/tools/installer/identity.py'); b=m['generate'](); m['unpack'](b); open('out/step3/IDENTITY.BIN','xb').write(b)"
docker run --rm --network none --platform linux/amd64 -v "$PWD:/w" y700-host:local sh /w/scripts/make_esp_metal.sh $V
```

生成引导镜像（用原机输入离线重做，结果与原机逐字节相同）：

```sh
python3 scripts/make_step2_v4.py       # 只含 UEFI，用于内存启动
python3 scripts/make_ram_v4.py         # 带 macOS 内核，用于分区前的硬件测试
python3 -B src/y700-macos/tools/boot-hook.py --android out/step4/backup/boot_b.bin --stage0 out/boot/stage0.bin --uefi out/step2/uefi-only.img -o out/step4/boot-dual.img
python3 scripts/check_dual.py out/step4/backup/boot_b.bin out/step4/boot-dual.img
python3 scripts/pins.py step2/uefi-only-v4.img step2/macos-ram-v4.img step4/boot-dual.img step4/backup/boot_b.bin
```

`check_dual.py` 必须七项全是 `PASS`，再运行 `pins.py` 登记摘要。

### 分区前先做内存启动测试

**需要机主同意重启。** 两次测试都不写 UFS 分区，但会写电源芯片里的启动状态字节。

```sh
python3 scripts/step2_boot.py $SN uefi
```

屏幕应显示 `No macos_esp partition with the EFI system type`，约 30 秒后回到 Android。若停在 fastboot，说明镜像没有启动，**不要继续**，用 `fastboot -s $SN reboot` 返回。

```sh
python3 scripts/usb_console.py logs/ram.log 180 &
python3 scripts/step2_boot.py $SN macos
```

屏幕显示内核日志。因为没有系统盘，不会进桌面，约 120 秒后由看门狗重启。在 `logs/ram.log` 里确认存储、显示、USB 驱动正常，再考虑分区。

## 7. 腾出 300 GiB（清空 Android 数据，未复验）

目标布局，扇区 4096 字节，范围含首尾：

| 分区 | 现在 | 之后 |
|---|---|---|
| 第 1–15 项 | 6–5,972,391 | 不变 |
| `userdata`（第 16 项） | 5,972,392–123,871,226 | 5,972,392–45,227,775，约 149.7 GiB |
| `unixnu`（第 17 项） | 无 | 45,227,776–123,870,975，300 GiB |

```sh
python3 scripts/plan_gpt.py
```

它核对原厂分区表，只在电脑上生成 `out/step3/stock/gpt-unixnu-*.bin`。用原机备份核对过，除分区的随机编号外，结果与平板上的分区表一致。

**写入没有现成脚本，这是整个过程最危险的一步。** 执行前要让机主看过具体计划，并确认数据已备份、有原厂包和救砖办法。要点：

1. Android 运行时正在使用 `userdata`，内核也不会立即采用新布局。优先选择离线方式（如 9008 模式），不要在 Android 正常运行时直接改表
2. 先写备份表：表项在 LBA 123871227，表头在 LBA 123871231。读回核对后再写主表 LBA 1–2，不改 LBA 0。`scripts/step3_gpt.py` 是同样顺序的例子，但它只用于第 8 步
3. 两份都读回一致后，清零 `userdata` 开头两个 4096 字节块，让 Android 重建文件系统
4. 重启并完成 Android 初始化，重新打开 USB 调试，重装 KernelSU 管理器并给 Shell 授权
5. 重做第 1 步，确认 `unixnu` 是 `sda17`，大小为 78,643,200 个扇区

恢复原分区表会把 macOS 区域划回 Android，同样需要重建 `userdata`。

## 8. 写入系统并拆分分区

数据先写进 `unixnu`，从闪存读回核对后才改分区表，中途失败不影响 Android。

制作写入工具和写入内容：

```sh
docker run --rm -v "$PWD:/w" y700-cc:local sh /w/scripts/partio_test.sh     # 末行应为 ALL OK
store() { docker run --rm --platform linux/amd64 -v y700-build-root:/root:ro -v "$PWD/src/y700-macos:/repo:ro" \
  -v "$PWD/out/step3:/out" -v "$PWD/scripts:/s:ro" y700-host:local python3 -B "/s/$1"; }
store make_store.py
store check_store.py                                                       # 应以 ok 开头
cp out/step3/esp-$V.img out/step3/esp.img
```

以平板**当前**的分区表为基础生成拆分表，并放入写入工具：

```sh
adb -s $SN exec-out "su -c 'dd if=/dev/block/sda bs=4096 count=6 2>/dev/null'" > out/step3/backup/gpt-primary.bin
adb -s $SN exec-out "su -c 'dd if=/dev/block/sda bs=4096 skip=123871226 count=6 2>/dev/null'" > out/step3/backup/gpt-tail.bin
python3 scripts/make_gpt.py
adb -s $SN push out/step3/partio /data/local/tmp/partio && adb -s $SN shell chmod 755 /data/local/tmp/partio
```

**得到机主同意后**写入。每条都看到 `verified` 再执行下一条。日志文件名不能改，提交分区表时会检查它们：

```sh
python3 scripts/step3_data.py $SN nvram  2>&1 | tee logs/step3/nvram.log
python3 scripts/step3_data.py $SN esp    2>&1 | tee logs/step3/esp.log
caffeinate -i python3 scripts/step3_data.py $SN store 2>&1 | tee logs/step3/store-write.log
python3 scripts/step3_data.py $SN header 2>&1 | tee logs/step3/header.log
```

`store` 要写约 20 GB。全部核对通过后，**再次征得同意**，提交分区表并重启：

```sh
python3 scripts/step3_gpt.py $SN commit 2>&1 | tee logs/step3/gpt.log      # 末行应含 commit done
adb -s $SN reboot
```

`unixnu` 会拆成 `macos_esp`（1 GiB）、`macos_nvram`（8 MiB）、`macos`（约 299 GiB）。`python3 scripts/step3_gpt.py $SN restore` 可还原成拆分前的分区表。

## 9. 首次启动和开机菜单

先不改 `boot_b`，从内存启动：

```sh
python3 scripts/step2_boot.py $SN uefi
```

出现菜单后用音量键选 macOS，电源键确认。首次启动后台任务多，CPU 会短时升温。

能进桌面后，用内存启动测试双系统镜像，确认菜单里的 macOS 和 Android 都能进入：

```sh
python3 scripts/step2_boot.py $SN dual
```

两边都正常，**征得同意后**写入 `boot_b`：

```sh
python3 scripts/step4_boot.py $SN dual
```

从菜单选 Android 会多重启一次，属正常。以后更换启动文件，在 Android 下运行：

```sh
python3 scripts/step3_esp.py $SN esp-metal-m2731.img
```

### 触摸启动菜单（可选）

带动画的图形菜单，可以触摸，音量键和电源键照常能用。只换 `macos_esp`，不改 `boot_b`。**先用文字菜单确认两个系统都能启动，再考虑换。** 原机只完成了首次启动：触摸正常，能进 macOS。帧率、反复启动和自动换回旧菜单都没有验证。

需要 Google Chrome、`numpy` 和网络（下载 Noto Sans SC 字体）。`$V` 是第 6 步已经构建好的组合：

```sh
sh scripts/menu.sh assets      # 图片素材，约 120 MB。系统版本号写在图里，升级后要重新生成
sh scripts/menu.sh check       # 两组测试都应以 PASS: 0 failures 结尾
sh scripts/menu.sh build
docker build --platform linux/arm64 -t y700-qemu:local - < docker/qemu.Dockerfile
sh scripts/menu.sh qemu        # 在 QEMU 的 UEFI 里运行，应出现 TEST end。模拟环境没有触控芯片，触控失败属正常
docker run --rm --network none --platform linux/amd64 -v "$PWD:/w" y700-host:local sh /w/scripts/make_esp_metal.sh $V menu
```

**征得机主同意后**，在 Android 下写入 `python3 scripts/step3_esp.py $SN esp-$V-menu.img`，数据线保持连接。

- 重启、关机和 Fastboot 按钮要长按约 1 秒。点空白处暂停倒计时
- 素材缺失、损坏或配置有误时，会自动显示原来的文字菜单
- 旧菜单作为 `UniXNU.prev.efi` 一起写入。依据源码，新菜单连续两次卡死后会换回它，期间平板可能停在 fastboot。这一点没有实测
- 要退回，在 Android 下写回 `esp-$V.img`

## 10. 验证与收尾

平板在 macOS 里且数据线连着电脑时，`tablet_sh.py` 以 root 执行命令：

```sh
python3 scripts/tablet_sh.py 'sw_vers; uname -v; sysctl hw.activecpu machdep.erhai_boot_guard machdep.sm8750_last_panic machdep.sm8750_last_reset machdep.sm8750_gpu_recovery' 15
```

- 系统为 27.3.1（26C91），`hw.activecpu` 为 8
- 启动 6 分钟后，`erhai_boot_guard` 应从 `armed` 变成 `healthy`
- 字太小时运行 `python3 scripts/tablet_js.py scripts/display_set.js`，设为 2 倍缩放、横屏
- 视频解码测试在 `tests/video/`：`gen.swift`（参数：文件、`h264` 或 `hevc`、宽、高）生成短片，`hwdec.swift` 逐帧核对
- 请机主试触控、声音、旋转、Wi-Fi 和外设。接外设前先拔掉连电脑的数据线
- **修改默认密码**
- 稳定后设 `Y700_USB_SHELL=0`，重新执行 `pack` 并更新 `macos_esp`，关闭 USB 调试终端

## 恢复

| 情况 | 做法 |
|---|---|
| 两个系统都进不去 | 按住电源键和音量下键约 10 秒进入 fastboot，运行 `python3 scripts/step4_boot.py $SN stock`，恢复原厂 `boot_b` |
| macOS 起不来，Android 正常 | 在 Android 下用 `step3_esp.py` 写回另一个配 27.3.1 的启动镜像 |
| 准备安装联想系统更新 | 先恢复原厂 `boot_b`。KernelSU 改过的 `init_boot_b` 也可能影响更新 |
| 彻底移除 macOS | 恢复原厂 `boot_b`，再写回原厂分区表并重建 `userdata`，会再次清空 Android 数据 |
| fastboot 也进不去 | 需要 9008 模式和原厂包，超出本仓库范围 |

## 从 27.3 原地升级到 27.3.1

适用于已经用同样布局装好 27.3 的平板，用户文件会保留。原机用这个方法升级成功。系统卷和启动文件必须一起换，只换一个会无法启动。先读各脚本开头的说明，再依次：

1. `scripts/step5_backup.py $SN`：只读备份整个 macOS
2. `docker/rehearse.sh flow DIR`：在电脑上完整演练。需要在数据卷 `/root/y700-build-2731/host/` 里准备 `partio` 和打过 `tests/update/apfsck-purgeable.patch` 的 `apfsck`
3. `scripts/step5_write.py $SN main`，再运行 `scripts/step5_write.py $SN isc`
4. `scripts/step3_esp.py $SN esp-metal-m2731.img`
