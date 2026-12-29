# 炎黄盈动 AWS PaaS BPM Skill

覆盖 6.3GA 和 7.1GA 的建模、业务验收、Java 扩展和排错。先从 [Skill 入口](SKILL.md)、[分版索引](references/INDEX.md) 和 [MCP / Java 接入](references/runtime.md) 开始。参考案例中的对象标识是示例，必须从目标平台重新读取。

[离线检查](scripts/check_environment.py)分开报告核心文件、通道入口与可选内容。7.1GA 核心检查通过后，按目标身份验证连接。无需创建示例业务应用。6.3GA 使用独立接入指引。

## 安装

从[公开发行页](https://github.com/waywayxia/aws-bpm-platform-skill/releases/tag/v0.3.19)下载 `aws-bpm-platform-skill-v0.3.19.zip`，解压时保留 `aws-bpm-platform` 第一层目录。可配套 [MCP v0.1.19](https://github.com/waywayxia/aws-bpm-platform-mcp/releases/tag/v0.1.19) 的 7.1GA macOS 运行包。完成后按[本机环境检查](references/runtime.md#本机环境检查)确认文件、平台与通道。下方为 Git 安装方式。

将发布标签的内容安装到宿主技能目录中的 `aws-bpm-platform/`，确保 `SKILL.md` 位于该目录第一层。使用 Git 稀疏检出的安装器若选择 `--path .`，可能只得到根文件。推荐用以下完整检出方式，在仓库外执行。若目标存在，先比较本地改动，避免覆盖自定义内容。

```bash
set -e
stage=$(mktemp -d)
git clone --depth 1 --branch v0.3.19 https://github.com/waywayxia/aws-bpm-platform-skill.git "$stage/repo"
cd "$stage/repo"
python3 scripts/validate.py
dest="${CODEX_HOME:-$HOME/.codex}/skills/aws-bpm-platform"
mkdir -p "$(dirname "$dest")"
mkdir "$dest"
git archive HEAD | tar -x -C "$dest"
python3 "$dest/scripts/validate.py"
```

安装后应能看到 `references/INDEX.md`、两套 `tools.json` 和 `schemas.json` 和 `scripts/check_tools.py`。已有安装时请保留本地修改，避免直接覆盖。平台地址和会话由本机运行环境维护。

## 版本检查与回退

在独立检出的仓库或已解压的发行包根目录运行 [update_skill.py](scripts/update_skill.py)。旧版没有此脚本时也可直接从新版目录执行。支持 macOS 和 Linux，需要 Python 3.11+，在线检查使用已登录的 gh。默认定位 CODEX_HOME 下的 skills/aws-bpm-platform，未设置时使用 ~/.codex。可用 --home 指向独立演练目录。

先执行只读检查，获取 installed 和 latest。脚本逐文件比对安装版本对应的 GitHub 标签，兼容只有标签的旧版。

    python3 scripts/update_skill.py

UPDATE_AVAILABLE 时，用返回的完整版本号执行更新。以下命令仅适用于 latest 为 v0.3.19 时。

    python3 scripts/update_skill.py --apply v0.3.19

LOCAL_CHANGES 表示检测到新增、修改或缺失的文件，先保留并核对本地定制。脚本忽略 .DS_Store 和 Python 缓存，不跟随符号链接。RELEASE_CHANGED 时重新检查版本。更新只替换 Skill，不更改平台应用、运行包或宿主配置。

脚本将旧目录移到同一主目录的 backups/aws-bpm-platform 下，返回 backup 编号。更新后执行安装目录中的 scripts/validate.py 和 scripts/check_environment.py --version 7ga。FILES_VERIFIED 表示文件核对通过。host 仍为 unverified 时，在新会话核对实际加载的 SKILL.md 版本及所选运行包。使用 6.3GA 时将版本参数改为 63ga。

需要回退时，在独立目录中执行以下命令，将 BACKUP_ID 替换成实际编号。回退离线完成，先核对当前文件和备份，再给当前版本另存备份。回退后保留新的编号以便恢复。

    python3 scripts/update_skill.py --rollback BACKUP_ID

## 一键准备本机 7.1GA 运行包

浏览器无需登录即可下载 [macOS 运行包](https://github.com/waywayxia/aws-bpm-platform-mcp/releases/download/v0.1.19/aws-bpm-platform-mcp-7.1ga-macos-v0.1.19.zip)。将文件放在下载目录，在 Skill 根目录用 Python 3.11+ 和 uv 执行以下命令，无需 gh。

    python3 scripts/prepare_runtime.py --archive "$HOME/Downloads/aws-bpm-platform-mcp-7.1ga-macos-v0.1.19.zip"

也可使用下方的 gh 方式。

在 Skill 根目录运行 `python3 scripts/prepare_runtime.py`。程序通过已登录的 gh 获取固定版本，校验后创建独立 Python 环境。运行包 v0.1.19 配套 Java 1.0.5，存量模型保护需升级服务端。后续见[分身份连接](references/runtime.md#选择实例身份)。此步骤不改宿主全局配置，不自动登录平台。

## 连接 Java 和 MCP

- 文档模式只需要本仓库。可直接提问「6.3GA 总分总如何等所有子计划完成」「7 平台如何只调整子表事件」。
- 在线模式需部署对应版本的 Java `com.awspaas.user.apps.tools.mcpserver`、发布工具集并在宿主配置独立 MCP 进程。Python 网关、平台 SDK、Gradle、应用安装包、Agent 和认证配置均独立提供。文档内标为“未随包提供”的材料只在原工作区中可用。
- 已具备配套运行工程时，用 `aws-dynamic-mcp --transport stdio --profile inspect` 进行本机只读接入。该选项需要本轮升级的运行工程，旧网关先检查 `--help`。6.3GA 用受信启动器注入本机 `/portal` 基址和独立配置。7.1GA 使用本机独立管理员配置。勿向 Skill 仓库写入凭据或启动器私有配置。该连接不提供写入工具。
- 模型变更、普通办理、应用运维按任务使用不同授权连接。未连接运行时不能声称已建模、部署或通过验收。7 的事务增强证据限本机单节点。

## 离线验证

使用 Python 3.11 及以上版本，在本目录执行。第二条的输入为宿主导出的脱敏工具清单，文件由调用方提供。

```bash
python3 scripts/validate.py
python3 scripts/check_tools.py --version 63ga --task model-read < tools-list.json
```

预检只比较名称、必填参数和只读等声明，不连接平台，不测试权限，不执行写操作。参考清单包含 6.3GA 的 34 项和 7.1GA 构建 4、5 的 50 项已验证定义（构建 3 已发布 44 项），实际会话可能只暴露其中一部分。

[按任务检查工具声明](references/runtime.md#按任务检查工具声明)覆盖两版平台的全部工具。使用 all 检查完整发布清单，角色通道按实际任务检查。离线回归执行 python3 -m unittest discover -s scripts。
