# DeepSeek 分支记录 · ace6-repo（2026-12-22）

## 分支归属与建立时间
- 分支：`ai/deepseek/20261222-mainlines`；归属 DeepSeek（DSH 主代理及其子代理；本记录执行者 `ace6-deepseek-handoff`）。
- 建立时间：2026-12-22 13:46:33 +0800 从 HEAD 创建（原名 `deepseek/20261222-mainlines`），13:48:05 +0800 重命名为 `ai/deepseek/20261222-mainlines`；旧分支保留。依据 `git reflog show --date=iso ai/deepseek/20261222-mainlines`。
- 分支描述：`DeepSeek (DSH) 20261222 统一工作分支；所有 AI 工作在此分支进行。`
- 覆盖范围：`ace6-repo` 与 `sources/*` 下 12 个仓库均在 `ai/deepseek/20261222-mainlines`。本文件只记录 `ace6-repo`。
- 基线提交：`090d10f2b5a9bad6d915f3331db9bfdd0a1ff290`（`fix(device): verify AK3 identity before runtime acceptance`，2026-09-27）。

## 本文件提交
- 本次只新增并提交本文件 `DEEPSEEK-BRANCH-20261222.md`；提交信息以 `[DeepSeek]` 开头，并带 `AI-Author: DeepSeek (DSH)` trailer。
- 按仓库配置使用 SSH 签名：`commit.gpgsign=true`、`gpg.format=ssh`、`user.signingkey=/home/gulingguang/.ssh/id_ed25519_signing.pub`、`gpg.ssh.allowedsignersfile=.git/ace6-allowed-signers`。

## 预存未提交工作（已快照提交）
- 分支建立时 `ace6-repo` 已有 130 项未提交改动：84 `D`、20 `M`、26 `??`；其中包含被 profile 锁引用的未跟踪补丁、归档、booted-kernel 公钥、`tests/test_ak3.py` 等（依据 2026-12-20 审计报告与 `git status`）。
- 2026-12-22 主代理在未改写内容的前提下，将这批预存改动快照提交为本分支提交 `9b6ddf3`（`[DeepSeek] snapshot: preserve pre-existing uncommitted Ace6 work`）；工作树现在干净。这些改动早于 DeepSeek 分支，不是 DeepSeek 新编写，也不代表已验证或发布。
- 旧分支 `refactor/ace6-profile-build` 仍指向 `090d10f`；此前 1d78d11 的分支记录仍保留；本次快照仅保存原有工作，未 reset/stash/清理。

## 外部交接与 A19 条件接收
- 外部交接文件：`/home/gulingguang/git/workspace/ace6/HANDOFF-20261220-DSH.md`（2026-12-22 新建）。
- 例外：`ace6` 顶层目录不是 Git 仓库（`git rev-parse` 报“不是 Git 仓库”）；上述 HANDOFF、`CODEX-HANDOFF.md`、`notes/`、`.scratch/` 等顶层材料不在本分支中；`ace6-repo` 内由本分支跟踪的新增文件只有本文件。
- A19 144/738 收口（只读结论）：**技术接收成立、流程未入册（有条件接收）**。候选 `services/configuration.cpp`（SHA-256 `3c98800ab2399d702aee1e6a6c8584d0ce1fa4f678244e7cbd36d3942a1f8534`）在固定源、固定合成边界内被旧 `ace6-continue` 于 2026-12-20 21:15–21:20 接收；审计专线独立复核确认候选/实施清单/固定归档/852 文件树/四阶段退出码/独立 strace 均一致，`trace.py` 修复未放宽判据。
- 未入册原因：A19 仍停在 2026-12-20 08:38:19 的停工/不接收记录，未追加该结论；收口报告第 88 行引用的 `ace6/HANDOFF-20261220-DSH.md`（及 `ace6-repo/HANDOFF-20261220-DSH.md`）当时不存在；21:10 新授权仅见收口报告自述，ace6 文件无留痕；收口复用原独立测试套件且由收口席自修 `trace.py`，独立性弱于从零第三方复核。
- 条件接收不能据此解除停工或推进发布；仅覆盖 A19:144 相关路径，未验实机、真实掉电/耐久、真实 daemon/HTTP/App。
- 依据：`/home/gulingguang/git/workspace/chatgpt/ace6-audit-20261220/AUDIT-REPORT.md`（SHA-256 `26b84babd22454bcdf5290898fc4a04896253db5f4c73cdd20a2769901bfa2ae`）与 `config-recover-closeout-independent-review.md`（SHA-256 `109e223a5a1f299f61b7bf6efb6f6b2f4904ab56637697df634c3e184b2f6ebc`）。

## 规则
- 所有 AI 在 Ace6 的工作只使用本分支；不新建其他 AI 分支、不切换到旧分支。
- 不推送/上传（不 `git push`）、不合入 main、不动远端。
- 不清理/重置脏工作树（不 `git clean`、`reset --hard`、`stash`、`checkout --` 等），不 add/提交其他脏项。
- 不连接设备/手机、不 ADB/fastboot、不刷机、不写设备、不安装/重启。
- 不上游同步、不联网；不碰 ELISH；不使用 GPT。
- 2026-12-22 小澪授权范围：除 ELISH 外继续；本轮只做离线、只读的分支与交接收口；不改产品/内核代码、不编译。
- 待小澪决定：本分支是否合入/推送、上游同步、修复/构建/签名/刷机与设备操作均需另行批准；A19 条件接收是否正式入册也待决定。
