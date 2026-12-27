# 按同一帧审片

脚本 [review.py](../scripts/review.py) 适合已经有动态样片的阶段。长渲染前要看的三张静帧，直接从项目渲染器按指定帧取出，不能为了用这个脚本先渲完整段。

## 输入

- 使用本地、方形像素、固定帧率的 MP4，至少三帧，画面方向已烘焙。脚本读第一条视频轨，需要容器记录帧数。取帧从零开始，以这条输入片段的第一帧为零点。
- 双片比较要求两版起点是同一个动作时刻，帧率、帧数和宽高比一致，可用不同分辨率。脚本核对规格和帧时间戳，语义上的起点由审片人核对。若修改了节奏，用共同事件重新标记对照点，分别取帧，避免硬拉齐。
- 用 Python 3.10 或更新版本运行。实测 Python 3.11、av 18.1、Pillow 13。缺依赖可在项目虚拟环境执行 `python -m pip install "av>=14" "Pillow>=10.1"`。本工具不调用系统 FFmpeg，生成对照视频需要 PyAV 可用的 libx264 编码器。

## 铜球过桥实验

下面的命令从项目根目录运行，假设技能装在 `.agents/skills/code-film-director`。如果下载了仓库，把前缀 `.agents/skills/` 改成 `skills/`。输出留在当前工作目录。重跑时给 `take` 和 `review-01` 都换个新名字。无须影片工程、GPU、素材或模型密钥。

```sh
python -m pip install "av>=14" "Pillow>=10.1" numpy
python .agents/skills/code-film-director/scripts/bridge.py take
python .agents/skills/code-film-director/scripts/review.py take/after.mp4 review-01 --before take/before.mp4 --frames 17 48 80
```

打开 `review-01/compare.mp4` 正常播放，再看 `review-01/frames.png`。先遮住球看桥面。球在桥中央时有没有把桥面压低？球离开后，桥面还有没有余振？这是一个可读的侧视动画实验，铜球按给定的水平速度行进，桥面采用简化的一阶受迫振动模型。它适合练习审片，工程受力需要另行计算。只想试用审片工具时可以换成自己的两个同长片段。

## 使用

在项目目录运行以下 PowerShell 命令。把路径和文件名换成实际版本。其他系统直接用脚本实际路径。每次指向**新的输出目录**，保留上次的审片结果。

```powershell
$review = '.agents/skills/code-film-director/scripts/review.py'
python $review 'boat-v1.mp4' 'review/boat-v1' --frames 120 150 191
python $review 'boat-v2.mp4' 'review/boat-v2' --before 'boat-v1.mp4' --frames 120 150 191
```

示例输入是 12 秒、24 fps 的完整《借风》。如只导出第 5 到第 8 秒，改用 `--frames 0 30 71`。省略该参数时，约取 10%、50%、90% 位置，仅用于快速浏览。

## 交给审片人的内容

- `frames.png` 包含三次采样及各自的帧号、秒数。双片模式每组左边 A 为改前，右边 B 为改后。
- `compare.mp4` 只在双片模式生成。按相同帧号逐帧并排、原帧率播放，静音。检查音画同步或微小材质变化时回到原始文件。
- 脚本会解码视频轨并输出当前版本的尺寸、帧率、帧数和计算时长。它无法判断脚滑、穿模、表演或音质。运行失败时忽略不完整的 `*.partial.mp4`，排查输入后换新目录重跑。

给出对照时说明观察结果。例如「第 150 帧翼根保持在折痕上。还需要连看 146–156 帧，确认翻转时没有跳位。」只有实际看过对应画面才写成结论。
