# Ace6 6.6.144 主线 provenance 记录（DeepSeek/DSH · 2026-12-22）

- 记录者：`ace6-mainline`（DSH 子代理；共享任务 `task-21`；Timeline `tree-691ef003e97e9079`）。
- 性质：仅新增并提交本记录文件；不改产品/内核源码、不改 `ace6-repo` 既有文件、不改 profile/lock、不 push、不联网、不操作设备、不碰 ELISH。
- 所属分支：`ai/deepseek/20261222-mainlines`（`ace6-repo`）；按仓库配置使用 SSH 签名（`commit.gpgsign=true`、`gpg.format=ssh`）。
- 完整报告：`/home/gulingguang/git/workspace/chatgpt/ace6-mainline-20261222/REPORT.md`（非 Git）。

## 内核仓/工作树

- 源仓：`/home/gulingguang/git/workspace/ace6/.scratch/a19-ktm-kernel24-20261215`（原 `lineage-24.0` @ `d19be24`、原工作树/index 未改；仅新增本地 ref 与 worktree）。
- 内核分支：`ai/deepseek/20261222-mainlines`（本地，未 push）；最终 HEAD `30bcba754fe1c187d55e4741a6f473df1dbeb01e`。
- worktree：`/home/gulingguang/git/worktrees/ace6-mainline-20261222/layout/kernel/oneplus/sm8750`（独立，干净）。
- 基线：tree `a17fefb6943336df097730a796c3a5e334a0cc40`（78,197 项；与 `.git/main2-port.index` 逐项相同）；基线提交 `83540c8cd955`，父提交 LineageOS 6.6.144 `01ee97578159bc9cb2a60f559d20510ce33add6a`；相对 `01ee9757` 192 路径（117 M、3 D、72 A）。
- 6e 源码恢复：`e49b99acc188`（GHSM v2 的 8 个 `drivers/virt/gunyah` 文件 + `certs/system_certificates.S` 去 `.balign 8`；其余与 `a17fefb6` 逐字节一致）；对应 6e 源 `.scratch/ktm144-ace03-certlink-20261218/kernel/oneplus/sm8750`，其 `fixed/Image` sha256 `6e870b7d5ab4d5a3a9c81a4f3fd5ee1bc24c73d744a00464aaced5ef832453e7`。

## 内核分支提交（`01ee9757..30bcba754fe1`，共 12 个；均 `[DeepSeek]` + `AI-Author: DeepSeek (DSH)`，kernel 仓未配置签名故未签）

| Commit | 主题 |
| --- | --- |
| `83540c8cd955` | baseline: import 6.6.144 kernel tree a17fefb6 |
| `e49b99acc188` | baseline: restore 6e candidate source (GHSM v2 + cert length fix) |
| `5d43692ff5b0` | drm/evdi: keep remaining head vblank alive after one head disconnects |
| `08070de59bd5` | docs: record 6.6.144 baseline, 6e source restore, and EVDI fix verification |
| `7eedbb6ce35b` | zram: reset the writeback budget on device reset |
| `cbc66e15952e` | ntsync: use standard misc device registration |
| `0487566ffbc2` | zram: do not mark a partially recompressible object incompressible |
| `eb4dff0a9f21` | sched: move sysv_sem/sysv_shm into Android KABI reserve 6-8 |
| `d571aedb34e3` | provenance: archive the 6e restore patches and rebuild chain |
| `4f547b84433d` | docs: update 6.6.144 mainline status (A06/A08/kABI/provenance) |
| `a5c6b872ed46` | cfs: record CFS_BANDWIDTH offline validation and fragment |
| `30bcba754fe1` | docs: record CFS_BANDWIDTH validation in the mainline status |

## 补丁 provenance（源文件与落点）

| 项目 | 原始来源（只读） | SHA-256 | 内核分支落点 |
| --- | --- | --- | --- |
| A07 EVDI 双屏修复 | 无旧补丁；本轮根因定位后新写（`evdi_ioctl_connect()` 仅最后 head 断开才 `evdi_flush_work()`） | 提交 `5d43692ff5b0`（`evdi_ioctl.c` +9/-2） | 已应用；QEMU drop=0/1 PASS |
| A07 mmap pin（既有） | `notes/deep-audit/A07/evdi-pin-pages-for-initial-mmap.patch` | `35bbdee908b9648ef7fd3519ef4f742eb87f176cc6c695fe81526a59c21c85a4` | 效果已在基线 `a17fefb6` 的 `evdi_gem.c`（sha256 `61405e9e…`）；仅存档于 `ace6-mainline/provenance/`，不重复应用 |
| A06 NTSync 标准注册 | `notes/deep-audit/A06/ntsync-registration-20261206/ntsync-standard-registration.patch` | `50eac4431f3948e5854cd5f128110c25615f218f4db66a058495087c88ea8715` | 提交 `cbc66e15952e`；QEMU 探针 `semaphore=PASS mutex=PASS auto_reset_event=PASS`、`NTSYNC_PROBE_RC=0` |
| A08 reset writeback 预算 | `notes/deep-audit/A19/validation-ace03-zram-reset-20261218/fix-writeback-reset.patch` | `957c2caba90b950f45006c57172ce916296b7b4b4ab642abc1e4944808327d41` | 提交 `7eedbb6ce35b`；zram 模块编译通过（未重跑 QEMU 行为夹具） |
| A08 重压缩误标 | 无旧补丁；按审计建议最小修复（`class_dropped`） | 提交 `0487566ffbc2` | zram 模块编译通过；运行时 A/B 未做 |
| DroidSpaces sched.h kABI | `ace6-repo/patches/integration/ace6-droidspaces-standard-6.6.patch`（sha256 `4d2873e5ef51c6231191b9a7c3518d5fa6efe2961fdd55dd5fdaea05c7a17ce3`）的 sched.h hunk | 提交 `eb4dff0a9f21` | BTF：`task_struct` 4800 B 不变；`sysvsem` 2120→3616、`sysvshm` 2128→3624，其后字段前移 24 B（ABI 变化，模块需按新头重建） |
| GHSM v2 + cert length | `.scratch/ktm144-ace03-certlink-20261218/kernel/oneplus/sm8750` | 提交 `e49b99acc188` | 8 个 gunyah 文件 + `certs/system_certificates.S` |

- 原始补丁归档位置：内核分支 `ace6-mainline/provenance/`（含 `SHA256SUMS`、`README.md`；提交 `d571aedb34e3`）。
- 构建输入（未入 Git）：6e `.config` sha256 `6aaa6ad8c8420ff7df8bdeec75b95ab5e0aa905f8e32ba95829756aeb4411df0`；公开证书 `signing_key.x509` sha256 `4827ca19133ff63ce6516e72cdcb0adbf56955590c56a06f94f90489de915619`。

## 验证摘要（离线）

- 最终候选基线镜像（非 CFS）：`build/out/arch/arm64/boot/Image` sha256 `901bf2beac40481e0af2d0920bd52e739184a256a30916b7801e7458ecc30724`，37,874,176 B；3 次 Image 构建 exit 0、0 error。
- EVDI 双屏：原 6e `6e870b7d…` drop=0/1 均 MISMATCH；修复后 `a578f0c7…`、`67a799e0…`、`901bf2be…`、CFS `eb671d18…` 的 drop=0/1 均 PASS（`preconditions_pass=22 other_fail=0`，exit 0）。
- zram 模块（A08）：reset 版 `zram.ko` sha256 `5ff7bdd9…`、reset+recomp 版 `33abe91d…`；独立 obj `modules_prepare` + 外部 `M=` 构建 exit 0；BTF 因 obj 无 vmlinux 跳过。运行时行为未重跑。
- CFS_BANDWIDTH：仅配置 `CONFIG_CFS_BANDWIDTH=y`（片段 `ace6-mainline/configs/cfs-bandwidth.fragment`）；镜像 `eb671d18…` 构建成功、QEMU NTSync 与 EVDI 双屏 PASS；但导出符号数 16,825 不变而 **163 条 CRC 改变**，`task_group` 512→768 B、`cfs_rq` 384→512 B、`rq` 3840→4032 B。**未并入 6e 候选/config 锁**，待小澪决定；若采用需重建 595 模块并做 CRC/BTF/真实装载验证。

## 仍未完成 / 边界

- 9 个 profile 锁仍为 6.6.142 `cb967c26…`；未建立 6.6.144 profile/lock；本轮未改 `profiles/`、`manifests/` 或任何补丁库文件。
- A07-003（32 位 compat）、A08 运行时 A/B、A06 Android SELinux/ueventd 节点策略、sched.h 后 595 模块重建/真实装载、模块尾签/信任链、AVB/回退、Stage B、刷机与实机验证均未做/未验。
- 门禁未变：`release_allowed=false`、Stage B `NOT_PASSED`、刷机 `NO-GO`。
- 未 push、未合入 main/旧分支、未联网/上游同步、未操作设备/ADB/fastboot/刷机、未碰 ELISH、未使用 GPT。
