# OnePlus Ace 6 内核构建与验证

项目状态更新于 **2026-11-28**。目标设备是 OnePlus Ace 6（`PLQ110 / ktm`，SM8750），内核系列为 6.6。仓库通过 profile 和源码锁复现内核构建，并把 AK3 产物绑定到具体的真机验收记录。

**候选内核 `d19be24` 的最小版、ReSukiSU + SUSFS 版与全功能 main-release-compat 版均已完成本地构建。** 全功能版通过了当前 ROM 模块的静态 ABI 对照，且使用与现用 boot 基线相同的 DER 模块签名证书。尚未刷写或真机启动。

> **当前处于重构与验收阶段，暂缓刷写 workflow 产物。** 历史启动证据来自一台运行 Project Infinity X（Android 16）的 Ace 6，覆盖归档记录中的具体构建包。发布验收待完成。

## 当前基线与证据

| 项目 | 已核实结果 |
| --- | --- |
| Git 分支 | 本轮研究基于 `refactor/ace6-profile-build` 的 `090d10f`。核对时远端同名分支也在该提交 |
| 本地仓库检查 | `python3 scripts/ci.py` 通过。79 个单测覆盖 profile、构建、漂移和设备采集逻辑 |
| 构建与包身份 | 九套默认 profile 的本地 AK3 ZIP 与包内 Image 均匹配各自 manifest。九个 ZIP 的 SHA-256 也与历史跨主机构建记录一致 |
| 远端构建 | 9 月全量运行的九个编译任务通过，候选上游的漂移任务单独失败 |
| 真机 | 9 月 6 日 ReSukiSU + SUSFS 的启动、root 和短时采样通过。9 月 7 日全功能兼容版有单独的启动后检查。两次均为部分验收 |

[T25 构建对照记录](archive/docs/evidence/t25-reproducibility-and-cross-host-20260919.json) · [全量 CI 运行](https://github.com/GuLingguang/oneplus-sm8750-kernel-pro-build/actions/runs/35448366308) · [9 月 6 日验收](archive/docs/evidence/t26-runtime.json) · [9 月 7 日验收](archive/docs/evidence/main-release-device-20260907.json)

远端 `main` 在核对时为 `a7f6772`。它和重构分支的共同基点是 `84a8903`。重构分支独有设备验收的 AK3 身份校验，`main` 独有两条 README 提交。 [分支比较](https://github.com/GuLingguang/oneplus-sm8750-kernel-pro-build/compare/090d10f2b5a9bad6d915f3331db9bfdd0a1ff290...a7f6772fb4f1878aff7eb305764225162f8e27af)

## 上游同步评估

| 源 | 当前锁定 | 2026-11-28 观察到的端点 | 同步时要核对的部分 |
| --- | --- | --- | --- |
| 内核 | `cb967c26c2c5` | `d19be24e86e1` | 分支已分叉。旧侧独有 1 个提交，新侧独有 209 个。核对配置与厂商模块加载 |
| 厂商模块 | `7d5d39a539dd` | `dd029b684984` | 分支已分叉。旧侧独有 18 个提交，新侧独有 36 个 |
| 设备树 | `ebb25e3526ad` | `2f46fad8ad30` | 有 55 个差异路径，涉及显示、相机和充电 |
| ReSukiSU | `9d0ff6aea9e2` | `99ff0a27ca54` | 旧地址跳转到 BakaSU。Kbuild 和 hook 实现有改动 |
| SUSFS | `937215cb3a1b` | `f98f08223bbf` | 主集成补丁和源码均变化。仓库当前构建使用内置快照 |
| EVDI | `d3b85f3251be` | `f091d8ad8537` | 端点比锁定快照多一个提交，修改 `evdi_lindroid_drv.c` |

上述旧 SHA 都能在空 Git 仓库按提交取得。内核与厂商模块用 `--filter=tree:0` 确认提交对象可达，完整源码冷下载仍待复核。

候选内核的 193 个差异路径里，有两个文件与现有补丁目标重叠。上游提交 `d645d30475a9` 已经包含 `certs/extract-cert.c` 的证书修复。在临时快照中略过该补丁后，九套默认 profile 的剩余步骤全部通过。Re:Kernel 在 `kernel/signal.c` 的补丁也按顺序通过。9 月全量组合的四条可选补丁与 38 个文件复制步骤同样通过，其中 LZ4 在旧基线和候选上都需要构建器允许的 fuzz。重放使用原锁定的功能源。

## 候选内核的本地构建

两次构建都使用 Clang r563880c 和 pahole v1.32，只在隔离副本的两份锁中更新内核提交，并移除上游已有的证书补丁。厂商模块、设备树、ReSukiSU 和 SUSFS 沿用原锁定提交。

| 组合 | 本地 AK3 产物 | ZIP SHA-256 |
| --- | --- | --- |
| 最小版 | `out/ace6-d19be24-20261128/minimal/Kernel-Ace6-Lingguang-20260920.zip` | `d654e796bf4661ba1cba090fd6443ad7057afdf7780be6b53b0e45524c03afff` |
| ReSukiSU + SUSFS | `out/ace6-d19be24-20261128/resukisu-susfs/Kernel-Ace6-Lingguang-ksu35115-20260920.zip` | `e80e5285e76b03f1237b15324b255736278f903909b6ead7c1c7de2142e23d07` |

两套 `olddefconfig` 结果均保留 `CONFIG_MODVERSIONS=y`、SHA-256 模块签名和原签名证书。新增的 SHA-1 和 SHA-224 选项为关闭状态。组合版实编版本号为 ReSukiSU `35115`，包内 `CONFIG_KSU=y` 和 `CONFIG_KSU_SUSFS=y`。

首轮最小编译使用默认 OpenSSL 4.1.0，在宿主证书工具 `extract-cert` 链接时缺少 `ENGINE_*` 符号。将构建进程的 `PKG_CONFIG_PATH` 指向 `/usr/lib/openssl-3/pkgconfig` 后，两个构建都使用本机已有的 OpenSSL 3.5.9。两次生成的 DER 证书均与原证书一致。

构建日志、候选锁、配置差异和逐项校验记录在本机的 `work/_tmp/ace6-d19be24-20261128/`。两套历史 AK3 和本轮全功能 AK3 均通过设备采集入口的 dry run。

### 11 月 28 日全功能版

| 项目 | 结果 |
| --- | --- |
| Profile | `ace6-main-release-compat-6.6` |
| 内核 | `d19be24e86e1`，`6.6.142-4k-gd19be24e86e1+` |
| Image SHA-256 | `41a12f84ce9688d2cd863126393e592c41dc45efe2faf4c5330db47f1a9550ea` |
| AK3 ZIP | `out/ace6-d19be24-20261128/main-release-compat-6.6/Kernel-Ace6-Lingguang-ksu35115-20261128.zip` |
| ZIP SHA-256 | `c4a44427129638e3c1320b440669d551a0c91e70944b760bd5da8b1b24786eae` |
| Clang / pahole | AOSP Clang 21.0.0 r563880c / pahole v1.31（按锁定源码和 libbpf 提交隔离构建） |
| 宿主 OpenSSL | 4.1.0；临时构建树只禁用不支持的 PKCS#11 ENGINE 分支，PEM 证书路径保持不变 |

与现用基线的 `.config` 对照只看到 LOCALVERSION、签名证书路径、关闭 SHA-1/SHA-224 签名选项以及 `RUST_IS_AVAILABLE=y` 四类差异；`CONFIG_MODVERSIONS=y` 和 SHA-256 模块签名保留。全功能候选的 DER 证书 SHA-256 为 `aa16f6445f985fd9fd2f5ec9670266c4cfcc09a2ac6f7dbce5214b394e73a146`，与当前活动 boot 基线完全一致。此前的 ReSukiSU + SUSFS 单独候选使用另一张证书，不作为本轮设备基线匹配候选。

当前 ROM 的 589 个 vendor/system 模块文件全部解析成功；563 个已加载模块与归档匹配，另一个已加载的 `vpnhide_kmod` 已单独核验。没有发现全功能候选新增的模块符号 CRC 回归。对照当前基线的 16,766 个共享导出，候选有 3 个 CRC 变化（均在 XFRM）、0 个删除和 17 个新增；Oplus 606 个、Qualcomm 2,519 个 ABI 清单符号均保持一致。静态比较不等于启动和运行时验收。

稳定输出目录还保存了 build manifest、完整构建日志、toolchain 校验、设备只读复核、ROM 模块比较和 SHA256SUMS。Profile 的 `release_allowed` 仍为 false。

用 9 月 6 日已启动的同 profile 构建对比 `vmlinux.symvers`，候选保留全部 16,717 个旧导出，新增 17 个。三个符号的 CRC 变化都在 XFRM。Oplus 清单里两版都导出的 606 个符号，以及 Qualcomm 清单里两版都导出的 2,519 个符号，CRC 和导出类型均一致。实际 ROM 模块的导入与加载待真机确认。详见本机验证目录的 `resukisu-susfs-symvers-comparison.json`。

## 11 月 28 日真机基线

通过 Termux SSH 和 Android root 读取 PLQ110，现用 ROM 是 `Project_Infinity-X-3.12-ktm-26.07.2026`（Android 16），活动槽为 `_a`。运行配置与活动分区解出的 Image 都匹配 9 月 7 日的 `ace6-main-release-compat-6.6` 构建。

本机 `device-backups/PLQ110-pre-kernel-20260928/boot_a.img` 与活动分区 SHA-256 完全一致，值为 `8454836ee975b01788e27ae59ece6b8428021c9aa50ab2b3a23c3238d1aad40b`。Android 报告的 bootloader 属性是 `locked/green`，现用内核配置启用了 SUSFS 的 bootconfig 伪装功能。实际 bootloader 状态待直接核对。

从当前 ROM 读取并解析了 vendor 和 system 的 589 个模块文件。563 个已加载模块可对应到这些文件，未发现候选给原本匹配的内核符号引入版本不匹配。另一个已加载模块的 Build ID 与文件相符，所依赖的 31 个内核导出符号仍在候选中，CRC 均一致。该文件缺少可比的版本记录。

Droidspaces 的 Debian Trixie 实例正在运行，zram 当前使用 `lz4kd`。已编的 `d19be24` ReSukiSU + SUSFS 组合配置会关闭 Droidspaces 和 Re:Kernel，zram 则使用 `lzo-rle`。同功能对照有利于把内核更新和功能配置变动分开验证。

11 月 28 日再次通过 Termux SSH 做只读复核：boot ID 前后相同，没有重启或写分区；活动槽仍为 `_a`，活动 `boot_a` 哈希继续匹配留存备份。当前 ZRAM 为 6 GiB / `lz4kd`，swap 文件为 2 GiB，Droidspaces 中 Debian Trixie 与 Kali 均在运行。Android 属性仍报告 locked/green，但 SUSFS bootconfig 伪装已启用，因此不能据此认定真实 bootloader 状态；还需直接进入 fastboot 核对。

本机记录位于 `work/_tmp/ace6-d19be24-20261128/device-ssh-20261128.NQiNcZ/`，本轮完整构建和 ABI 记录位于 `work/_tmp/ace6-d19be24-20261128/full-parity/`。

## 9 月启动回归

前三个本地 ZIP 同名。核对时以 ZIP SHA-256 和内嵌配置识别。

| 本地产物目录 | ZIP SHA-256 前缀 | 已有结果 |
| --- | --- | --- |
| `out/20260928-fullall/` | `b6fea11eece65622` | 用户报告 bootloop，recovery 也无法进入 |
| `out/20260928-A/` | `89ba8781de2eb771` | 配置回退对照包，尚无启动结果 |
| `out/20260928-full/` | `612beb313f205489` | 与默认兼容 profile 的包逐字节一致，尚无该包的启动结果 |
| `out/main-release-compat-6.6/` | `1c890fe6f9d63d24` | 9 月 7 日有启动后验收记录的包 |

全量原包与配置回退包用了相同的 `config_id` 和 `lock_id`，两份 Image 的 Kconfig 不同。配置回退包与 9 月 7 日可启动包的内嵌 Kconfig 只差 pahole 版本和签名密钥路径，两份 Image 仍有字节差异。启动失败的具体原因待设备对照。

9 月 28 日的回滚备份位于工作区的 `device-backups/PLQ110-pre-kernel-20260928/boot_a.img`，SHA-256 为 `8454836ee975b01788e27ae59ece6b8428021c9aa50ab2b3a23c3238d1aad40b`。接手核对时 ADB 和 fastboot 均未列出设备。

## 常用检查

从仓库根目录运行。

```bash
python3 scripts/ci.py
./reproduce.sh --profile ace6-minimal-6.6 --dry-run
./check_device.sh --build-out out/ace6-resukisu-susfs-inline-6.6 --dry-run
```

构建器从 [profile](profiles/) 和 [源码锁](manifests/locks/) 解析输入，在 `work/` 准备源码，生成的 AK3 与 `build-manifest.json` 位于 `out/`。设备采集入口核对 ZIP 哈希、内核 banner 和内嵌配置。真机通过短时采集时，结论仍为 `partial-pass`。完整发布验收还包括相机拍摄、通话和蜂窝数据、充电、休眠唤醒、长期稳定性及回滚。 [构建入口](scripts/build.py) · [采集入口](scripts/device.py) · [CI 工作流](.github/workflows/ci.yml)

## 下一步

1. 先直接核对真实 bootloader 状态、可用写入通道和回滚方式；Android 的 locked/green 属性受 SUSFS 伪装影响，不能作为依据。
2. 完成 EVDI/虚拟 HCI、Re:Kernel userspace 协议和 ZRAM writeback backing-device 的运行时核验。
3. 只有在确认回滚路径并获得明确刷写授权后，才对全功能候选做受控启动测试；当前没有刷写任何分区。9 月配置回退包的 bootloop 对照另行处理。

## 历史档案

[归档目录](archive/) 保留原 README、贡献指南、执行记录、证据和截图。原文里的旧代码路径可以到 [归档前的仓库快照](https://github.com/GuLingguang/oneplus-sm8750-kernel-pro-build/tree/090d10f2b5a9bad6d915f3331db9bfdd0a1ff290) 对照。

- [旧中文说明](archive/README_zh.md) · [旧英文说明](archive/README.md) · [历史执行记录](archive/docs/) · [贡献指南](archive/CONTRIBUTING_zh.md)
- 本机的 DSH 交接、接手评估、ROM CpuTracker 报告和旧构建笔记在 `archive/work/`。同目录的 `archive-manifest.json` 记录原路径和 SHA-256。
- [问题报告模板](.github/ISSUE_TEMPLATE/bug_report_zh.md) · [GPL-2.0 许可证](LICENSE)
