# Course Video Auto Merger

一个适合个人课程录制工作流的 **自动化无损拼接工具**。  
它会持续监听指定文件夹，在检测到新视频且确认上传完成后，自动完成：**扫描 → 排序 → 校验 → 无损拼接 → 生成报告 → 邮件发送 → 安全清理原片段**。

---

## ✨ 项目简介

在录课场景里，一节课常常会被录成多个片段。  
如果每次都手动导入剪辑软件、排序、导出、等待重新编码，再核对有没有漏片段或顺序错误，流程会非常繁琐。

这个项目的目标很明确：

- 不做复杂剪辑
- 不重新编码
- 只做自动化拼接
- 尽量减少重复劳动和人工失误

当多个片段的视频参数兼容时，程序会调用 **FFmpeg stream copy** 进行无损拼接，速度很快，几乎不需要等待渲染，也不会产生二次画质损失。

---

## ✅ 适用场景

这个项目特别适合下面这类需求：

- 一节课程被录成多个连续片段
- 只需要按顺序拼接，不需要剪辑
- 希望尽量快地生成完整视频
- 希望自动产出报告，方便核对是否漏片段或顺序错误
- 希望流程尽可能无人值守

---

## 🚀 核心功能

- 监听指定文件夹中的新视频
- 仅识别视频文件，自动忽略其他文件
- 等待文件上传完成后再处理，避免半传输状态误触发
- 自动读取视频元数据（时长、creation_time、编码参数等）
- 按时间顺序排序，并带有多重兜底策略
- 自动检查是否满足无损拼接条件
- 使用 FFmpeg concat demuxer 进行无损拼接
- 生成详细拼接报告
- 将报告保存到本地
- 通过 Gmail 自动发送报告
- 仅在拼接成功且校验通过时删除原始片段

---

## 🧭 工作流程

```text
上传视频到监听目录
        ↓
检测到新视频文件
        ↓
等待文件大小稳定，确认上传完成
        ↓
扫描当前目录内全部视频
        ↓
读取元数据并排序
        ↓
检查是否满足无损拼接条件
        ↓
执行 FFmpeg 无损拼接
        ↓
校验输出时长
        ↓
生成本地报告并发送 Gmail
        ↓
若校验通过，则删除原始片段
```

---

## 📦 项目结构

```text
course-video-auto-merger/
├── README.md
├── .gitignore
├── requirements.txt
├── .env.example
├── run.py
├── src/
│   └── auto_merger/
│       ├── __init__.py
│       ├── cleaner.py
│       ├── concat.py
│       ├── config.py
│       ├── logger.py
│       ├── mailer.py
│       ├── main.py
│       ├── metadata.py
│       ├── models.py
│       ├── pipeline.py
│       ├── report.py
│       ├── sorter.py
│       ├── stability.py
│       ├── video_scan.py
│       └── watcher.py
├── data/
│   ├── inbox/
│   ├── output/
│   ├── reports/
│   ├── logs/
│   └── temp/
└── tests/
```

---


## ⚙️ 环境要求

- macOS
- Python 3.10 或更高版本
- FFmpeg（需包含 `ffmpeg` 与 `ffprobe`）
- Gmail 账号
- Gmail App Password（用于 SMTP 发信）

---

## 🛠️ 安装步骤

### 1. 克隆仓库

```bash
git clone <your-repo-url>
cd course-video-auto-merger
```

### 2. 创建并激活虚拟环境

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 FFmpeg

如果已安装可跳过。

使用 Homebrew：

```bash
brew install ffmpeg
```

安装完成后可检查：

```bash
ffmpeg -version
ffprobe -version
```

### 5. 配置环境变量

```bash
cp .env.example .env
```

---

## 🔐 环境变量配置

`.env` 示例：

```env
WATCH_FOLDER=./data/inbox
OUTPUT_FOLDER=./data/output
REPORT_FOLDER=./data/reports
LOG_FOLDER=./data/logs
TEMP_FOLDER=./data/temp

VIDEO_EXTENSIONS=.mp4,.mov,.m4v,.mkv

STABLE_SECONDS=60
POLL_INTERVAL_SECONDS=5
STABLE_ROUNDS_REQUIRED=3
DURATION_TOLERANCE_SECONDS=0.5

GMAIL_SMTP_HOST=smtp.gmail.com
GMAIL_SMTP_PORT=587
GMAIL_SENDER=your_gmail@gmail.com
GMAIL_APP_PASSWORD=your_16_digit_app_password
GMAIL_RECEIVER=your_gmail@gmail.com
```

### 主要配置项说明

| 配置项 | 作用 |
|---|---|
| `WATCH_FOLDER` | 监听目录，待拼接视频放在这里 |
| `OUTPUT_FOLDER` | 拼接后视频输出目录 |
| `REPORT_FOLDER` | 拼接报告保存目录 |
| `LOG_FOLDER` | 日志目录 |
| `TEMP_FOLDER` | 临时文件目录，如 FFmpeg file list |
| `VIDEO_EXTENSIONS` | 可识别的视频扩展名列表 |
| `POLL_INTERVAL_SECONDS` | 稳定性检测轮询间隔 |
| `STABLE_ROUNDS_REQUIRED` | 连续多少轮文件大小不变才视为上传完成 |
| `DURATION_TOLERANCE_SECONDS` | 输入总时长与输出时长允许误差 |
| `GMAIL_SENDER` | 发件邮箱 |
| `GMAIL_APP_PASSWORD` | Gmail App Password，不是登录密码 |
| `GMAIL_RECEIVER` | 收件邮箱 |

---

## 📧 Gmail 配置说明

如果希望程序自动发送拼接报告邮件，需要配置 Gmail SMTP。

基本流程如下：

1. 登录 Google 账号
2. 开启两步验证（2-Step Verification）
3. 生成 App Password
4. 将该密码填入 `.env` 中的 `GMAIL_APP_PASSWORD`

### 注意事项

- 不能直接使用 Gmail 登录密码
- 必须使用 App Password
- 如果更改 Google 主密码，旧的 App Password 可能失效，需要重新生成

---

## ▶️ 如何运行

### 手动运行

在项目根目录执行：

```bash
source .venv/bin/activate
python3 run.py
```

程序启动后会持续监听 `WATCH_FOLDER`。

### 典型使用方式

1. 启动程序
2. 将课程视频片段上传到 `data/inbox/`
3. 等待程序自动检测、排序、拼接、校验、发送报告
4. 在 `data/output/` 查看拼接后视频
5. 在 `data/reports/` 查看本地报告
6. 在 Gmail 中查看报告邮件

---

## 📤 输出内容

### 1. 拼接后的视频

默认保存在：

```text
data/output/
```

示例文件名：

```text
merged_20260322_235959.mp4
```

### 2. 拼接报告

默认保存在：

```text
data/reports/
```

示例文件名：

```text
merge_report_20260322_235959.txt
```

### 3. 邮件报告

程序会将报告作为附件发送到配置好的 Gmail 收件箱。

---

## 📋 报告内容包含什么

拼接报告会尽量提供足够的信息，帮助快速核对结果是否正确，包括：

- 本次一共拼接了多少段视频
- 每段视频的文件名
- 每段视频的时长
- 每段视频的 `creation_time`
- 每段排序所依据的来源
- 每段视频流参数
- 每段音频流参数
- 所有片段时长总和
- 输出视频总时长
- 两者差值
- 是否在允许误差范围内一致
- FFmpeg 是否执行成功
- 输出文件名
- 是否删除原始片段
- FFmpeg 日志摘录

---

## 🧠 排序逻辑

程序会优先按录制时间排序，并使用以下兜底策略：

1. `format.tags.creation_time`
2. `stream.tags.creation_time`
3. 文件系统时间
4. 文件名排序兜底

这样设计是因为不同设备、不同封装格式下，时间元数据并不总是完整或一致，必须准备兜底方案以避免排序失败。

---

## 🎬 无损拼接说明

本项目使用 **FFmpeg concat demuxer** 进行无损拼接。

这意味着：

- 速度快
- 不重新编码
- 不需要漫长导出
- 不会带来二次画质损失

但前提是多个视频片段的关键参数要足够一致，例如：

- 视频编码一致
- 分辨率一致
- 像素格式一致
- 音频编码一致
- 采样率一致
- 声道数一致

> 备注：帧率字符串不完全一致，并不一定代表不能拼接；实际判断应更关注数值层面的兼容性，而不是字面字符串是否一模一样。

如果不满足这些条件，程序会停止无损拼接，并在报告中写明原因。此时不会删除原始片段。

---

## 🗑️ 删除原始片段的规则

程序不会在任何情况下“盲删”原始视频。

只有当以下条件全部满足时，才会删除原片段：

- 兼容性检查通过
- FFmpeg 拼接成功
- 输出文件存在
- 输出文件可正常读取
- 输出视频时长与输入总时长差值在允许范围内

只要任意一个条件不满足，原片段都会保留，方便人工排查。

---

## 💡 日常使用建议

- 同一节课尽量使用同一设备、同一录制方式
- 尽量保持视频参数一致
- 只把本次需要参与拼接的视频放进 `inbox`
- 不想参与下一轮拼接的文件提前移走
- 定期检查 `output` 和 `reports`

---

## 🧰 维护建议

### 1. 定期检查 Gmail 发送功能

如果某天邮件发送失败，优先检查：

- App Password 是否仍然有效
- Gmail 发件账号是否有变更
- `.env` 配置是否正确

### 2. 定期更新依赖

```bash
pip list --outdated
```

更新前建议先提交 Git，避免升级后出现兼容性问题难以回退。

### 3. 升级 FFmpeg 前先记录当前版本

建议先确认旧环境可稳定工作，再升级 FFmpeg。  
升级后最好用一批测试视频重新跑一遍，确认行为一致。

### 4. 不要把 `.env` 提交到 GitHub

`.env` 中通常包含敏感信息，不应上传到公开仓库。  
仓库中只保留 `.env.example` 作为模板即可。

### 5. 长期保留一批测试样本

建议保留一小批已经验证过“完全正常”的视频片段。  
以后修改代码、迁移电脑、升级依赖时，都可以用它们做快速回归测试。

---

## ❓ 常见问题

### 为什么程序没有处理某个文件？

可能原因包括：

- 文件扩展名不在 `VIDEO_EXTENSIONS` 中
- 文件尚未上传完成
- 文件不是普通文件
- 当前已有一轮处理在执行中，新的事件被忽略

### 为什么程序没有删除原始片段？

最常见的原因：

- 无损拼接兼容性检查未通过
- FFmpeg 执行失败
- 输出文件时长校验未通过

这是刻意设计的安全机制，用来避免误删原始素材。

### 为什么输出视频时长和输入片段总时长不是绝对完全一样？

视频容器、时间戳、封装精度等因素可能带来极小误差。  
因此项目采用“允许误差范围”而不是要求绝对零误差。

---

## 🔭 后续可扩展方向

- 更完善的日志系统
- 命令行参数支持
- 更丰富的报告格式（CSV / HTML）
- 失败通知增强
- GUI 界面
- 自动归档历史输出
- 支持更多邮件服务
- 增加单元测试

---

## 🔒 安全说明

本项目默认面向个人自动化场景。  
请不要将以下敏感内容直接公开上传：

- 真实邮箱账号信息
- Gmail App Password
- 课程原始素材
- 私有目录结构与路径信息

---

## 🍎 macOS 开机自启动（launchd）

如果希望程序在 Mac 登录后自动开始监听，可以使用 `launchd`。

### 基本思路

1. 在 `~/Library/LaunchAgents/` 下创建一个 `.plist` 文件
2. 配置虚拟环境中的 Python 路径、`run.py` 路径、工作目录和日志路径
3. 使用 `launchctl` 加载该任务
4. 之后每次登录时，程序会自动启动

### 示例命令

```bash
launchctl load ~/Library/LaunchAgents/com.nian.course-video-auto-merger.plist
```

---

## 📄 License

如需开源发布，建议补充合适的 License，例如：

- MIT License
- Apache-2.0

如果暂时只供个人使用，也可以先不添加。

---

## 🙌 总结

`Course Video Auto Merger` 的核心价值不是“把视频拼起来”这么简单，  
而是把一整套原本繁琐、容易出错、重复性很高的录课后处理流程，尽可能自动化、标准化、可核对化。

适合个人课程录制、资料整理、分段视频快速合并等场景。
