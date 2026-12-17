# Academic homepage

日常更新只需要改 `content/` 中的 HTML 文件。网站显示英文。生成器只发布 `_site/` 的内容。

| 文件 | 修改内容 |
| --- | --- |
| `content/profile.html` | 姓名、头像、履历、研究方向、邮箱、CV、GitHub、X、RedNote、Bilibili、Blog |
| `content/papers.html` | 所有论文记录，每篇一个 `<article>` |
| `content/data.html` | 所有数据集记录，每个一个 `<article>` |
| `templates/home.html` | 首页布局 |
| `templates/list.html`、`templates/detail.html` | 论文和数据集的列表、详情页布局 |
| `templates/base.html`、`templates/style.css`、`templates/icons/` | 公共页面结构、样式、图标 |

## 预览

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/) 后，在仓库根目录执行：

```sh
uv run build.py --serve
```

打开 <http://127.0.0.1:8000/>。保存内容或模板后刷新浏览器即可。端口冲突时加 `--port 8173`。按 Ctrl+C 停止。

如果要离线查看，运行 `uv run build.py`，然后双击根目录的 `index.html`（跳转到 `_site/index.html`）。离线模式下每次修改后需重新生成。不要手工修改 `_site/`。

## 更新个人资料

在 `content/profile.html` 内保留现有的 `id`，替换标签内的文字或 `href`。邮箱填纯地址，生成器会加上 `mailto:`。自我介绍第一段写学校和履历，第二段写当前研究。社交图标按链接在文件中的顺序显示，小红书用 `id="xhs"`。例如：

```html
<div id="bio">
  <p>I’m a master’s student at ...</p>
  <p>My current research focuses on ...</p>
</div>
<a id="cv" href="files/cv.pdf">CV</a>
<a id="blog" href="https://example.org/blog/">Blog</a>
```

头像默认用根目录的 `avatar.jpg`。本地附件统一放在根目录下的 `files/`（按需创建），引用时使用 `files/...`，无需加 `../`。此外可直接填完整外链。`files/` 的全部内容会公开发布。

## 新增论文 / 数据集

将对应 HTML 文件顶部注释中的 `<article>...</article>` 复制到 `-->` **下方**，填写内容，删除不需要的字段。比如在 `content/papers.html` 末尾添加：

```html
<article id="my-paper-2026">
  <h2>My Paper Title</h2>
  <time>2026-01-15</time>
  <p class="authors">First Author, Second Author</p>
  <p class="venue">Conference Name</p>
  <a href="files/my-paper.pdf">Paper</a>
  <a href="https://example.org/code">Code</a>
  <div class="abstract">The full abstract goes here.</div>
</article>
```

替换示例链接。生成器将把它列入 `/papers/`，并生成 `/papers/my-paper-2026/`。数据集用 `class="overview"`，网址为 `/data/记录id/`。

- 必填 `id` 和 `<h2>`。同一文件内的 `id` 不能重复；使用小写英文字母、数字、连字符和下划线，以字母或数字开头。分享后保留 `id`，可随时修改标题。
- `<time>` 使用 `YYYY-MM-DD`，按日期从新到旧排序，未填日期的记录排在最后。
- `<p class="summary">` 用于列表预览，未填时自动摘取摘要或概述。资源按钮用直接放在 `<article>` 内的 `<a>`，每个链接生成一个按钮。正文中的链接仍然显示在原处。
- 详情页可另加 `<img>`、`<p class="citation">` 和 `<pre>`（BibTeX）。在 HTML 文本中用 `&lt;` 表示小于号，用 `&amp;` 表示与号。
- 删除一整条 `<article>` 后重新生成，列表和对应详情页都会更新。

## 发布到 GitHub Pages

仓库的 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。将源文件和 `.github/workflows/pages.yml` 推送到 `main` 后，工作流会构建并部署网站。后续可以直接在 GitHub 网页编辑 `content/` 下的文件并提交到 `main`。也可通过 **Actions → Publish homepage → Run workflow** 手动发布。
