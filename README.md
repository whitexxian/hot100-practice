# Hot 100 本地刷题

独立的 Windows 桌面刷题工具，不会读取、修改或依赖父目录中已有的软件。

## 功能

- 内置 100 道练习：题号、难度、标签、分别撰写的中文题目描述、示例输入/输出及解释。
- 按关键词、难度、完成状态和收藏状态筛选；可随机抽题。
- 每题都有本地笔记和 Python 代码草稿，自动保存至本目录的 `hot100_progress.json`。
- 支持白色/黑色模式，选择会自动保存；程序窗口不显示标题文字。
- Python 草稿区支持行号、基础语法高亮、Tab 四空格及冒号后回车自动缩进。
- 100 题都有内置的本地用例；点击“运行并判定”即可自动检查，不用填写输入或输出；执行时间限制为 5 秒。
- 完成与收藏进度完全保存在本地。
- 可点击按钮在默认浏览器中打开对应 LeetCode 官方题目页面，以查阅完整官方题干。
- 在授权范围内可缓存官方公开题干与图片，离线优先显示已缓存内容。
- 初次打开题目使用已缓存的官方 Python 3 模板；已有草稿优先，不会被模板覆盖。
- 每日计划可设置题量、优先专题和难度，支持将题目加入今天或明天的队列。
- 每题可展开“提示”，了解相关数据结构、简短可运行的 Python 示例和思考方向。
- 窗口分为可拖拽调宽的三列：左侧题目清单与今日计划、中间题干与题目操作、右侧笔记／Python 代码／测试结果；左列较窄，右列较宽。
- 右列优先给 Python 代码编辑器留出高度；运行结果以绿色 AC 或红色 WA 表示。修改代码后旧判定会清空，避免误读。
- 24 座铜、银、金、白金四级奖杯，配有原创金属质感图标及滑入、渐显的解锁动画；可点顶部“奖杯”查看解锁条件。

> 仅在有授权时同步和使用官方内容。未缓存到的题目仍显示原创描述；题目页不再附加本地判题接口的说明。

> 本地运行器不是安全沙箱，也无法获得 LeetCode 的隐藏用例。通过内置测试只能说明已通过这些本地样例，不能代表平台通过；请勿运行不可信代码。

## 授权题干和用例

本机已从公开接口缓存了中文题干和官方 Python 3 模板。在授权范围内重试同步模板或缓存插图：

```powershell
Set-Location "D:\Learning\Paper-G\hot100_practice"
python .\sync_official.py --templates-only
python .\cache_assets.py
```

当前题单已与官网“LeetCode 热题 100”学习计划的 100 道题核对一致，100 道中文题干全部缓存在本地。旧题单里 6 道误列题目的缓存自动备份为 `official_content.json.before_hot100_fix.bak`；旧进度首次加载时会备份为 `hot100_progress.json.before_hot100_fix.bak`，再清除这 6 个编号上的旧代码和完成标记，以免把旧答案错挂到新题。其他 94 道题的编号和进度保持不变。

公开接口提供的示例输入只是文本，不是可直接运行的完整测试集。如果授权方实际提供结构化用例，可在已有题目条目中添加 `cases` 字段。请勿用下面的最小示例覆盖整份缓存：

```json
{
  "problems": {
	"two-sum": {
	  "html": "<p>这里填授权题干的 HTML</p>",
	  "cases": [{"args": [[3, 4], 7], "expected": [0, 1], "note": "授权用例"}]
	}
  }
}
```

导入的用例会接在原本地用例之后运行。`args` 和 `expected` 需遵守本软件的 `solve` 参数和返回值约定。隐藏用例仅能在授权方提供实际数据后导入，无法从公开接口取得。

## 写代码与判题

直接在默认 LeetCode Python 3 模板的类方法中完成代码，然后点击“运行并判定”。旧版 `solve(*args)` 草稿仍支持运行，例如：

```python
def solve(nums, target):
	seen = {}
	for index, value in enumerate(nums):
		if target - value in seen:
			return [seen[target - value], index]
		seen[value] = index
```

上述例子也可直接在“两数之和”中运行。判题器自动适配常见的官方 `Solution` 方法、链表/树节点与设计类。它仅使用本地用例，并不等同于平台的隐藏测试；部分引用身份、复杂度约束不能仅凭本地用例证明。

## 每日计划

新进度的每日计划默认为空；可手动加入今日计划，也可在顶部“每日计划”设置题数（1–20）、专题和难度，确认后才启用自动生成。启用后第二天会生成新计划；重启或切换题目不会改变当天的计划。详情页可手动加入今日计划或排入明日优先队列；移除今日计划的题目不会删除代码、完成或 AC 记录。配置与计划保存在 `hot100_progress.json`。

## 成就奖杯

- **铜奖杯（12 座）**：首次加入今日计划、查看提示、写下非空笔记、AC 简单题或中等题，以及 1、5、20 题里程碑、连续 5 天 AC、周末 AC、同一天 2 道不同题 AC、隔天重刷等挑战。
- **银奖杯（6 座）**：AC 全部简单题、首次 AC 困难题、50 道不同题 AC、连续 7 或 14 天 AC、同一天 5 道不同题 AC。
- **金奖杯（5 座）**：AC 全部中等题、AC 全部困难题、75 道不同题 AC、首次每日计划 AK、连续 30 天 AC。
- **白金奖杯（仅 1 座）**：100 道不同题 AC 且集齐其余所有奖杯。

只有点击“运行并判定”且该题所有本地用例通过，才记一次 AC；同一道题重复通过不会增加不同题目或同日不同题目的计数，但隔天重刷可解锁对应趣味奖杯。首次操作奖杯仅在实际手动加入、打开提示或写入非空笔记时触发；多座奖杯同时解锁会依次播放动画。手动标记完成仍可用于自己的进度管理，但不作为奖杯的 AC 凭证。成就记录保存在 `hot100_progress.json`，已废止奖杯在加载时从展示中排除，其他旧进度仍可继续加载；以前尚未记录的历史运行无法推算为 AC。

## 运行

需要 Python 3.9+：

```powershell
Set-Location "D:\Learning\Paper-G\hot100_practice"
python -m pip install -r .\requirements.txt
python .\main.py
```

## 测试

```powershell
Set-Location "D:\Learning\Paper-G\hot100_practice"
python -m unittest -v .\test_hot100.py
python -m unittest -v .\test_gui.py
```

## 打包为 Windows 程序

在 Windows PowerShell 中运行：

```powershell
Set-Location "D:\Learning\Paper-G\hot100_practice"
python -m pip install -r .\requirements-build.txt
.\build.ps1
```

运行 `dist\Hot100Practice\Hot100Practice.exe`；分发时复制**整个** `dist\Hot100Practice` 文件夹，不要只复制 exe。打包了题库和本地图片，但**不会打包个人进度**，也不要求目标机器安装 Python。

打包版本默认将进度写到 `%LOCALAPPDATA%\Hot100Practice\hot100_progress.json`。若要沿用当前源码版进度，先退出程序，再将原目录的 `hot100_progress.json` 复制到该路径（首次运行可自动创建目录）；也可以将备份的进度放在 exe 同目录，使用便携模式，前提是该目录可写。切勿用新建的空进度覆盖旧文件。源码版仍在项目目录读写进度。

## 数据文件

- `problems.py`：只读的本地题目元数据。
- `practice_cases.py`、`full_statements.py` 和 `study_guide.py`：内置用例、原创题目描述、示例解释及本地接口说明。
- `official_content.json` 和 `official_assets/`：授权题干、用例与图片的本地缓存。
- `hot100_progress.json`：个人进度、笔记、代码与主题；已有文件仍可继续使用。









