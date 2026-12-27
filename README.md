# 小游戏教学案例

通过小游戏学习数据结构和编程技巧。每个子目录是一个独立项目，包含可运行代码、测试和教学文档。

仓库地址：https://github.com/gaohtao/game-learning.git

开发计划见 [`docs/plan/`](docs/plan/)。

## 子项目

| 名称 | 目录 | 简介 |
| --- | --- | --- |
| 2048 | [`game-2048/`](game-2048/) | 本地桌面版经典 2048。用 4×4 棋盘讲解二维数组、栈和局面映射，并带有自动演示与“下一步”提示。 |
| 扫雷 | [`game-minesweeper/`](game-minesweeper/) | 本地桌面版扫雷。可选三种棋盘和三档难度，带计时与记录；用八邻域映射和递归展开讲解数据结构，并提供自动演示与下一步提示。 |
| 推箱子 | [`game-sokoban/`](game-sokoban/) | 本地桌面版推箱子。包含 20 个关卡，用集合、栈和广度优先搜索讲解局面表示与自动求解。 |
| 华容道 | [`game-klotski/`](game-klotski/) | 本地桌面版华容道。包含 20 种开局，用棋子坐标讲解局面映射，并提供深度优先、广度优先和 A* 求解。 |
| 俄罗斯方块 | [`game-tetris/`](game-tetris/) | 本地桌面版俄罗斯方块。速度 5 档，经典款 7 种、扩展款 25 种，带消除动画和 AI 自动演示。 |
| 坦克大战 | [`game-tank/`](game-tank/) | 本地桌面版坦克大战。10 个关卡，支持手动、自动运行和 A* 寻敌，并讲解分层绘图与碰撞。 |
| 捕鱼大作战 | [`game-fishing/`](game-fishing/) | 本地桌面版捕鱼。可更换背景，1.0 手动开炮，2.0 自动捕鱼并计算提前量。 |
| 雷霆战机 | [`game-thunder/`](game-thunder/) | 本地桌面版纵版射击。5 关 Boss，P/B 道具升级，地图滚动，可随时切换自动。 |
| 贪吃蛇 | [`game-snake/`](game-snake/) | 本地桌面版彩色贪吃蛇。1.0 手动，2.0 自动寻路，并讲解队列运动模型。 |
| 斗地主 | [`game-doudizhu/`](game-doudizhu/) | 本地桌面版斗地主。1.0 手动，2.0 自动，讲解状态机、牌型扫描和手牌价值。 |
| 五子棋 | [`game-gomoku/`](game-gomoku/) | 本地桌面版五子棋。1.0 人机对战，2.0 自动对弈，讲解棋盘模型和搜索选点。 |

### 2048

- **名称**：2048 小游戏
- **目录**：`game-2048/`
- **简介**：经典滑动合并游戏。棋盘用二维数组表示，悔棋用快照栈保存。项目按门模型完成需求、设计、编码、测试和部署，并配有数学模型与 AI 策略教学总结。
- **运行**：

```bash
cd game-2048
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：局面如何映射成二维数组，移动和合并如何改写数组，悔棋如何用栈恢复上一局面。
- **文档**：见 `game-2048/README.md` 与 `game-2048/docs/`。

### 扫雷

- **名称**：扫雷小游戏
- **目录**：`game-minesweeper/`
- **简介**：经典扫雷。支持大中小棋盘、高中低难度、计时、分数记录和时间记录。2.0 提供自动演示和玩家下一步提示。
- **运行**：

```bash
cd game-minesweeper
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：格子如何映射到二维数组，八邻域如何计数，空白区域如何递归展开。
- **文档**：见 `game-minesweeper/README.md` 与 `game-minesweeper/docs/`。

### 推箱子

- **名称**：推箱子小游戏
- **目录**：`game-sokoban/`
- **简介**：经典推箱子。20 个关卡，支持选关、悔棋、通关记录、自动演示和下一步提示。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-sokoban
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：静态地图与动态局面如何分开，箱子为什么用集合保存，求解为什么用广度优先搜索。
- **文档**：见 `game-sokoban/README.md` 与 `game-sokoban/docs/`。

### 华容道

- **名称**：华容道小游戏
- **目录**：`game-klotski/`
- **简介**：经典华容道。20 种开局，支持选局、悔棋、通关记录、自动演示和下一步提示。搜索可选深度优先、广度优先和 A*。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-klotski
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：棋子坐标如何映射到棋盘，悔棋如何用栈恢复，三种搜索如何找通路。
- **文档**：见 `game-klotski/README.md` 与 `game-klotski/docs/`。

### 俄罗斯方块

- **名称**：俄罗斯方块小游戏
- **目录**：`game-tetris/`
- **简介**：经典俄罗斯方块。速度 5 档，方块彩色。经典款 7 种，扩展款 25 种。支持消除动画、最高分和 AI 自动演示。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-tetris
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：棋盘如何映射成二维数组，方块如何旋转，AI 如何给落点打分。
- **文档**：见 `game-tetris/README.md` 与 `game-tetris/docs/`。

### 坦克大战

- **名称**：坦克大战小游戏
- **目录**：`game-tank/`
- **简介**：10 个关卡。1.0 手动，2.0 自动运行，3.0 用 A* 寻敌。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-tank
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：分层绘图、子弹矩形碰撞、A* 寻路。
- **文档**：见 `game-tank/README.md` 与 `game-tank/docs/`。

### 捕鱼大作战

- **名称**：捕鱼大作战小游戏
- **目录**：`game-fishing/`
- **简介**：参考捕鱼达人的炮台瞄准玩法。可更换背景。1.0 手动开炮，2.0 自动捕鱼并计算提前量。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-fishing
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：鱼群怎样用位置和速度表示，自动模式怎样用截击方程计算提前量。
- **文档**：见 `game-fishing/README.md` 与 `game-fishing/docs/`。

### 雷霆战机

- **名称**：雷霆战机小游戏
- **目录**：`game-thunder/`
- **简介**：单人纵版射击。5 个关卡，每关一名 Boss。多种子弹，可吃 P/B 道具并升级。地图滚动。1.0 手动，2.0 可随时切换自动。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-thunder
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：滚动地图与坐标系，多种子弹与矩形碰撞，自动躲避与瞄准。
- **文档**：见 `game-thunder/README.md` 与 `game-thunder/docs/`。

### 贪吃蛇

- **名称**：贪吃蛇小游戏
- **目录**：`game-snake/`
- **简介**：彩色贪吃蛇。1.0 手动转向，2.0 自动寻路。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-snake
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：蛇怎样用队列移动，自动模式怎样寻路并检查安全空间。
- **文档**：见 `game-snake/README.md` 与 `game-snake/docs/`。

### 斗地主

- **名称**：斗地主小游戏
- **目录**：`game-doudizhu/`
- **简介**：规则仿照欢乐斗地主并做教学简化。1.0 手动叫分和出牌，2.0 自动运行。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-doudizhu
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：状态机与出牌轮转，牌型扫描，手牌价值与叫分跟牌。
- **文档**：见 `game-doudizhu/README.md` 与 `game-doudizhu/docs/`。

### 五子棋

- **名称**：五子棋小游戏
- **目录**：`game-gomoku/`
- **简介**：15×15 五子棋。1.0 玩家执黑与电脑对战，2.0 双方自动对弈。界面按 2 倍分辨率绘制。
- **运行**：

```bash
cd game-gomoku
python3 -m pip install -r requirements.txt
python3 run.py
```

- **教学重点**：棋盘二维数组与胜负判定，电脑怎样搜索选点并预判对手。
- **文档**：见 `game-gomoku/README.md` 与 `game-gomoku/docs/`。
