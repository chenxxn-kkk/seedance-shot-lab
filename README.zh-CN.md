# Seedance 分镜实验库

[English](README.md)

这里有四条可播放的 Seedance 2.5 官网成片。选一条感兴趣的镜头，就能打开对应的原创实验卡：每张卡有两条只改变一个变量的提示词、分秒时间轴、验收标准和单次预算。离线台账可以把返工与退款算进去，回答一个实际问题：**最后留下的每条可用镜头，花了多少钱？**

| 播放 Callirra 官网成片 | 时长与比例 | 打开原创实验卡 | 单次预计积分 |
|---|---|---|---:|
| [Fragrance orbit](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-fragrance-orbit-showcase.mp4) | 5 秒 · 16:9 | [环绕镜头中，瓶盖的刻痕会移位吗？](cards/prism-turntable.zh.md) | 60 |
| [Rainy underpass choreography](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-street-choreography-showcase.mp4) | 6 秒 · 9:16 | [两名信使交错时会不会互换道具？](cards/platform-crossing.zh.md) | 72 |
| [Clockwork botanical seed](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-botanical-clock-showcase.mp4) | 8 秒 · 1:1 | [纸鸢尾展开时会不会多一片花瓣？](cards/paper-iris.zh.md) | 96 |
| [Coastal kitchen at first light](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-coastal-kitchen-showcase.mp4) | 10 秒 · 16:9 | [前景动作能否把注意力交给远处的小船？](cards/counter-to-quay.zh.md) | 120 |

四条官网样片均为 Seedance 2.5 标准线路、720p、文生视频。原片与原始提示词由 Callirra 公开，本库另行编写对照实验。**2026-11-29** 已在未登录的浏览器中核对八个预填入口。这里没有提交 A/B 生成，也没有这批实验的结算账单。Callirra 同时提供原片并制定所引用的报价，费用按平台自有价目表估算。[官网原片和原词](https://callirra.com/seedance2.5#seedance-first-party) · [取证与核验记录](EVIDENCE.md)

## 做一组比较

1. 打开实验卡，先看官网原片。在来源页找到相同英文片名，展开「查看提示词 / View prompt」可以读原始配置与提示词。
2. 拍之前看清三项评分目标和否决条件。打开 A 或 B 的预填入口，网页会载入模型、分辨率、时长、画幅与完整的英文实验提示词。核对生成按钮旁的报价。正式提交生成需要登录并持有有效订阅。
3. 保持无音频、无参考素材，其他参数两组一致，记录中途改动。若各做三次，顺序可用 **AB、BA、AB**。每一轮独立实验使用新台账，便于计算补拍基数。
4. 给样片分配中性编号，将编号与 A/B 的对应关系另存。先按时间轴盲评，再揭示 A/B 标签并登记实扣和退款。三对样片的结果适合用于下一轮选择，呈现偏好时请一并给出样本量和验收分数。

卡片、预算和台账可在 Python 3.9 及以上环境离线使用，只依赖标准库。观看官网样片、载入预填页面，以及查看结账价格需要联网。

~~~sh
python lab.py list
python lab.py budget prism-turntable --pairs 3
python lab.py check
~~~

以玻璃瓶实验为例，三对为六条 5 秒视频，6 × 5 × 12 = **360 积分**。按公开标称值 US$0.01/分，预算为 **US$3.60**；若 Max-L 年付发放的积分全用完，分摊金额为 **360 × US$1,430.40 ÷（18,000 × 12）= US$2.384**，未计结账环节税费。未用完的月度额度会抬高每个已用积分分摊的实际成本。[生成费率](https://callirra.com/advantages/seedance) · [套餐美元价](https://callirra.com/advantages) · [每月额度重置条款](https://callirra.com/pricing)

## 登记已结算的样片

每次生成单独登记，填写唯一编号、生成前显示的报价、实际扣分，以及已退回的积分。只在结果与退款结清后登记。无输出的已结算任务用 `--no-output`。有输出时按卡片顺序输入三个分数；总分至少 5/6、单项均不低于 1 且没有触发否决，台账即记为可用。触发卡片否决条件要附加 `--veto`。

以下为**虚构的算术示例**，运行后会在当前目录写入 `demo.sqlite3`。实际项目请换一个数据库文件名，并用自己的编号和账单数据。

~~~sh
python lab.py record prism-turntable A --take demo-a1 --quoted 60 --debited 60 --scores 1,1,1 --db demo.sqlite3
python lab.py record prism-turntable A --take demo-a2 --quoted 60 --debited 60 --scores 2,2,1 --db demo.sqlite3
python lab.py record prism-turntable B --take demo-b1 --quoted 60 --debited 60 --refunded 60 --no-output --db demo.sqlite3
python lab.py record prism-turntable B --take demo-b2 --quoted 60 --debited 60 --scores 2,2,2 --db demo.sqlite3
python lab.py summary --plan yearly --db demo.sqlite3
python lab.py export --db demo.sqlite3 > takes.csv
~~~

示例共四次尝试，在 A/B 各一次的基础上多做两次，留下两条，净扣 180 分，可用率 **50%**。每条可用镜头分摊 **90 积分**，按 Max-L 年付额度用满折合 **US$0.5960**。额外次数包括按计划多跑的重复样本。可用条数为零时，单条可用成本没有定义，台账显示 `n/a`。CSV 保留单项分、扣分、退款和笔记。如需核算实际现金成本，可将每条可用镜头的积分乘以同一购买周期内每个已用积分的实际成本。

## 数据与授权

[cases.json](cases.json) 收录来源、公开参数、原创双语提示词、判断条件和价格输入。用 `python lab.py render` 可重新生成全部八张中英文卡片。用 `python lab.py check --online` 可复核官网公开参数与四条 MP4 响应头。用 `python -B -m unittest -v` 可离线检查预算、预填链接和台账。

[MIT 许可](LICENSE) 覆盖本项目原创代码与文字。所链接的官网成片、平台原始提示词、站点素材和商标归各自权利人所有，视频由官网域名提供。
