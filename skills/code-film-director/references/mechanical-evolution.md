# 从《Mechanical Evolution》借什么

方法来自 Pradeep Kapoor 的九步图文指南、[项目说明](https://github.com/pradeepxkapoor/mechanical-evolution#readme)、源码和实际视频抽看。下列两条视频各有自己的时间轴。示例只借拍法，新片按自己的场景和材料设计动作。

## 把拍法落到三维镜头里

[动画正片](https://x.com/pradeepXkapoor/status/2136576984243388456/video/1)约 00:05 的夹爪与石块、00:48 的轮胎拼合、01:23 的水下场景和 01:55 的巨足排水，分别可以用来检查接触、传动、空间层次和尺度。用户要这种写实质感时，验证镜头应直接覆盖主角、场景和最难的交互。简单几何的动作试验只验证时序。

- **微距里要有真结构。** 选一个能影响轮廓或接触的细节，用真实厚度、转轴、倒角或纤维建出来。对焦关键接触面，让前景遮挡和远景产生不同速度的视差。看 [零件层次](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/parts.py#L82-L132) 和 [开场摄影](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/act1.py#L96-L108)。
- **同一束光下能认出材质。** 用大形起伏、中尺度磨损与细微粗糙度分工。微纹理跟着表面走，湿区改变高光宽度和反射，边缘厚度在逆光下可读。用同机位小幅移动检查高光是否滑过曲面、花纹是否稳住。参考 [材质着色](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/shaders/pt.slang#L117-L153)。
- **让力的来源留在画面里。** 追踪一个接触点，再看动作怎样传到邻近部位。重物先压弯支撑，卸力后支撑回弹。镜头变远时，留一个观众已认识的尺度参照，让沙、水、纸或植被响应。参考 [地面接触](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/direct.py#L78-L86) 与 [连续关节重组](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/hull.py#L72-L85)。

## 从特效拆解里学审片

[制作拆解](https://x.com/pradeepXkapoor/status/2136576986609045662/video/1)约 00:18–00:29 按阶段展示同一段动作，00:37–00:48 对比多次迭代，00:57 展示动作曲线，01:09 展示水下环境修改。应用时根据问题选一种检查。

| 问题 | 怎么验证 |
| --- | --- |
| 造型糊在一起 | 锁定相机、帧号、几何和随机种子，看白模的轮廓与接触阴影。 |
| 质感像塑料 | 比较无光照的固有色、带光照渲染、调色终稿。分别定位纹理、反射或后期问题。 |
| 动作一顿一顿 | 两版同步播放，逐帧记录关键点在世界空间的位置，画出相邻帧位移除以时间间隔的速度曲线。先排除有意停顿和剪辑切点。 |
| 环境看起来空 | 同一机位比较前景遮挡、中景参照和远景空气透视，先补能说明尺度或受力的那一层。 |

只展示实际保存的版本和真实渲染层。项目没有对应记录时明确说明缺项。公开项目的 [渲染器](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/gpu.py#L151-L177)使用辅助缓冲，制作分层演示仍需要单独导出或重渲。内置审片脚本处理已渲染的视频。

## 三件可以迁移到新片的事

**让一个物件承担两次任务。** [水下段代码](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/evo/hull.py)让入水后失去作用的双翼向前合拢、锁住，形成船首，再点火推进。拍这类动作要让观众追得上同一条边、一颗铆钉或一处颜色。先留一镜让人看到旧办法行不通，变形后再用全景交代它如何奏效。

**分开管理素材时间与成片时间。** [渲染脚本](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/long_cut/render.py)按段保存镜头。[精剪表](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/fast_cut/edl.py)定义每镜用哪段源帧、占几拍以及镜头缩放。改剪辑点时尽量复用源片。若有变速，按对应关系查动作在成片里的新帧号。以最终时间安排声音。

**用声音留下主角的身份。** [配乐脚本](https://github.com/pradeepxkapoor/mechanical-evolution/blob/main/fast_cut/score.py)用一个短旋律贯穿小机器和巨型形态，随体型改变配器。换成自己的片子，可以让同一次轻敲在开场薄而短、在结尾低而长。先确定落点，再判断它有没有盖住关键动作声。

## 如何读这份剪辑表

公开精剪表每拍 26 帧，时间基准是每秒 60 帧。按镜头逐项累计，含半拍，合计 77 镜、7787 帧，约 129.78 秒。下表描述剪辑表中七组镜头的功能，供判断篇幅时参考。

| 起点（秒） | 画面任务 | 剪辑时优先保留 |
| ---: | --- | --- |
| 0.00 | 苏醒、试探、跨过裂隙 | 危险尺度和第一次伸腿着力 |
| 32.93 | 风沙掩埋，组装车轮 | 被困与脱困的对照 |
| 60.23 | 陆地走到尽头，展翼飞行 | 轮子失效的原因和升空的瞬间 |
| 82.33 | 由翼成船 | 合拢、锁定和推进 |
| 91.00 | 海面后退，巨浪袭来 | 退潮的反常和撞击前的停顿 |
| 103.13 | 从局部重新组装 | 熟悉的零件与新尺度的联系 |
| 116.57 | 巨型形态对抗海浪 | 对环境的影响及最初形态的回声 |

指南起稿要求 60 秒、4K。公开工程先渲约 3 分 37 秒的长版，再输出约 2 分 10 秒的 1080p60 精剪版和较小副本。新项目以用户的交付要求为准。原工程的 Windows、Python 3.12 和 Vulkan 光追环境只与运行那份工程有关。本技能不依赖原仓库。
