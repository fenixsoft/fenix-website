# fenix-website

Fenix 框架（Fenix Harness，Fenix Loop Engineering Framework）的官方网站项目，用于呈现框架的产品介绍、能力说明、文档入口与社区信息。

本工程由 Fenix 框架自身管理：通过 `.fenix/` 骨架接入 Fenix Harness daemon，以 SPEC 闭环驱动网站的设计、实现与验证。

## 站点

- 界面真相源：`specs/website-home-primary-pages/prototype/`（五页 HTML：index / why / capabilities / docs / community；品红极光配色、中英双语、熵增叙事；设计约束见根目录 [`DESIGN.md`](DESIGN.md)）。
- 技术形态：零外部依赖的纯静态 HTML/CSS/JS，无框架、无运行时构建；构建脚本为 Python 标准库实现。
- 动态数据（构建时注入，站点本体无后端）：
  - `help/*.html`（中文，lang=zh-CN）与 `help/en/*.html`（英文覆写层，lang=en）渲染页与 docs.html 文档卡片：浅克隆 [fenixsoft/fenix-harness](https://github.com/fenixsoft/fenix-harness) 的 `docs/help/` 整棵子树（含 `en/` 英文覆写、`diagrams/` 语义图、`images/` 截图、`manifest.json` 目录清单），以原型自带渲染管线生成；目录（顺序/分组/双标题）由 `manifest.json` 驱动；
  - community.html 数据卡 stars / forks / open issues：GitHub 公共 API 真实值（API 失败时注入 `--` 占位并打印 WARN，构建不失败）；
  - community.html「近期动态」：GitHub Releases API 取 [fenixsoft/fenix-harness](https://github.com/fenixsoft/fenix-harness) 与 [fenixsoft/dsh-plugins](https://github.com/fenixsoft/dsh-plugins) 各最近 3 个 Release（版本链到 release 页 · 发布日期 · 上一版→本版对比链接），整体替换原型里的示意行；API 失败时注入直链两仓库 Releases 页的兜底行并打印 WARN。
- 构建时同步净化原型脚手架（仿样横幅、annotator.js、配色 dock），站点交互（中英切换、移动端菜单、灯箱）与原型一致。

## 本地构建与预览

```bash
python3 build_site.py                                 # 构建到 site/dist/（净化 + 文档渲染 + 数据注入 + 完整性校验 + 本地冒烟）
python3 -m http.server 8000 --directory site/dist     # 人工预览 http://localhost:8000
```

要求：Python 3.10+（仅标准库）。`site/dist/` 为构建产物（已 gitignore），每次构建原子替换。

### 上游内容（docs/help 与 agents）

网站消费 Fenix Harness 仓库的两个子树，**不依赖任何 Fenix Harness 服务地址**：

| 内容 | 用途 | 来源 |
|---|---|---|
| `docs/help/`（整棵子树） | 文档中心 34 篇中文 + 33 篇英文覆写 + `diagrams/` 语义 SVG 图 + `images/` 截图 + `manifest.json` 目录清单 + `*.txt` 索引 | `upstream/docs/help/` |
| `agents/*.md` | 首页 16 张 Agent 卡片 + 提示词弹窗 | `upstream/agents/` |

产出布局：中文页 `help/<slug>.html`（扁平，lang=zh-CN），英文页 `help/en/<相对路径>.html`（与中文同相对路径，lang=en，无英文版的文档如 CHANGELOG 不出英文页）；docs.html 卡片分组、排序与中英标题由 `manifest.json` 驱动（Fenix Harness 侧有 `--check` 测试守护清单与文件树一致）。

`upstream/` 是**入库的副本**（约 4.7MB），含 `.source.json` 记录来源 commit 与同步时间：

```bash
python3 tools/sync_upstream.py            # 联网刷新副本（git 优先，失败降级 tarball）
python3 tools/sync_upstream.py --check    # 校验副本完整性
FENIX_HARNESS_UPSTREAM_OFFLINE=1 python3 build_site.py   # 离线构建，只用副本
```

构建时自动执行「联网刷新 → 失败回退副本并告警」，所以**上游不可达也能构建**；副本变更进入 `git diff`，可审查上游改了什么。`.site-cache/` 仅作为同步暂存（已 gitignore）。

## 部署（GitHub Pages）

push 到 main 自动触发 [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml)：构建站点后经官方 Actions 链（actions/configure-pages → actions/upload-pages-artifact → actions/deploy-pages）发布到 `https://fenixsoft.github.io/fenix-website/`。并发组自动取消同分支旧部署。

站点默认语言为英文（无本地存储偏好的访客首屏英文；手动切换中文后经 localStorage 记忆）。构建层在 `sanitize` 末尾做确定性替换（`<html lang>`、i18n 引擎初始值与回退），原型真相源保持不动。

## CDN 加速（腾讯云）

Pages 部署成功后，同一 workflow 的 `cdn-refresh` job 自动执行腾讯云 CDN 刷新与预热（迁移自 ~/ppt 工程）：

- `scripts/cdn-refresh.js`：目录刷新（`PurgePathCache`，覆盖站点全部文件）+ 关键页预热（`PushUrlsCache`，境内节点）；凭据缺失时跳过、调用失败不阻断部署链（continue-on-error 双保险）。
- 预热清单由 workflow 按真相源/副本文件树生成（五页 + help 中文渲染页 + `help/en/` 英文渲染页），清单写入 `warmup-urls.txt`（运行时产物，已 gitignore）。
- 域名形态：`dev.icyfenix.cn` 已绑定为 Pages 自定义域（仓库根 [CNAME](CNAME)，Pages API cname=dev.icyfenix.cn，https_enforced=False），CDN 回源 Host=加速域名即可，域名根即站点根；站点经腾讯云边缘加速，Pages 与 CDN 两入口并存。若未来 CDN 配置路径前缀/重写，经 workflow env `SITE_BASE` 单点调整。
- 本地手动刷新：`npm ci && CDN_DOMAIN=<域名> TENCENT_SECRET_ID=<id> TENCENT_SECRET_KEY=<key> npm run cdn:refresh`（需 Node 18+）。

## 人工步骤（一次性）

1. `gh auth login`：完成 GitHub CLI 认证（交互式，无法由 Agent 代做）。
2. `bash scripts/setup_pages.sh`：启用 Pages（build_type=github-actions）并校验 workflow 权限；幂等可重跑，未认证时给出指引退出。
3. 完成判定：推送 main 后 deploy-pages workflow 跑绿，`https://fenixsoft.github.io/fenix-website/` 五页全 200。
